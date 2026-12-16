"""
Arduino Uno USB Serial Bridge for Windows 11.
Detects real COM ports via pyserial, reads line-based contact & button events,
supports Bench Test Mode, and handles USB disconnection & auto-reconnection safely.
"""

from __future__ import annotations

from collections import deque
import threading
import time
from typing import Any, Callable

try:
    import serial
    import serial.tools.list_ports

    PYSERIAL_AVAILABLE = True
except ImportError:
    serial = None
    PYSERIAL_AVAILABLE = False


class ArduinoSerialService:
    """Thread-safe USB Serial listener for Arduino Uno buzz wire controller."""

    ARDUINO_HINTS = ("arduino", "uno", "ch340", "usb serial", "usb-serial", "atmega", "wch")

    def __init__(
        self,
        on_event: Callable[[str, dict[str, Any]], None] | None = None,
        baud_rate: int = 115200,
    ) -> None:
        self._on_event = on_event
        self._baud_rate = baud_rate
        self._lock = threading.RLock()
        self._serial: Any = None
        self._port: str | None = None
        self._preferred_port: str = "AUTO"
        self._connected = False
        self._running = False
        self._auto_reconnect = False
        self._test_mode = False
        self._thread: threading.Thread | None = None
        self._reconnect_thread: threading.Thread | None = None
        self._last_seen: str | None = None
        self._last_error: str | None = None
        self._last_raw_line: str | None = None
        self._serial_log: deque[dict[str, str]] = deque(maxlen=30)

    def list_ports(self) -> list[dict[str, str]]:
        """Return real Windows COM ports currently visible to the OS."""
        if not PYSERIAL_AVAILABLE:
            return []
        ports = []
        for p in serial.tools.list_ports.comports():
            desc = p.description or "Serial Device"
            is_likely = any(h in desc.lower() for h in self.ARDUINO_HINTS)
            ports.append(
                {
                    "device": p.device,
                    "description": desc,
                    "hwid": p.hwid or "",
                    "likely_arduino": "true" if is_likely else "false",
                }
            )
        return ports

    def find_arduino_port(self) -> str | None:
        """Return the best candidate COM port for an attached Arduino Uno, or None."""
        ports = self.list_ports()
        for p in ports:
            if p["likely_arduino"] == "true":
                return p["device"]
        return ports[0]["device"] if len(ports) == 1 else None

    def set_auto_reconnect(self, enabled: bool) -> bool:
        with self._lock:
            self._auto_reconnect = bool(enabled)
            if self._auto_reconnect and (self._reconnect_thread is None or not self._reconnect_thread.is_alive()):
                self._reconnect_thread = threading.Thread(
                    target=self._reconnect_loop, name="ArduinoReconnect", daemon=True
                )
                self._reconnect_thread.start()
            return self._auto_reconnect

    def _reconnect_loop(self) -> None:
        while self._auto_reconnect:
            time.sleep(3.0)
            if not self._auto_reconnect:
                break
            if not self._connected and PYSERIAL_AVAILABLE:
                target = self.find_arduino_port() if self._preferred_port.upper() == "AUTO" else self._preferred_port
                if target:
                    self.connect(port=self._preferred_port, baud_rate=self._baud_rate)

    def set_test_mode(self, enabled: bool) -> dict[str, Any]:
        with self._lock:
            self._test_mode = bool(enabled)
            if self._connected:
                self.send_command("TEST:ON" if self._test_mode else "TEST:OFF")
            return self.status()

    def connect(self, port: str = "AUTO", baud_rate: int | None = None) -> dict[str, Any]:
        """Attempt real USB serial connection to Arduino Uno."""
        if not PYSERIAL_AVAILABLE:
            self._last_error = "pyserial package is not installed."
            return self.status()

        with self._lock:
            self._preferred_port = port
            self._close_active_serial()
            target_port = self.find_arduino_port() if port.upper() == "AUTO" else port
            if not target_port:
                self._last_error = "No Arduino Uno COM port detected over USB."
                return self.status()

            baud = baud_rate or self._baud_rate
            try:
                ser = serial.Serial(target_port, baudrate=baud, timeout=0.5)
                time.sleep(0.25)
                self._serial = ser
                self._port = target_port
                self._baud_rate = baud
                self._connected = True
                self._last_error = None
                self._last_seen = time.strftime("%Y-%m-%d %H:%M:%S")
                self._log_line("SYS", f"Connected to {target_port} @ {baud}")
                self._start_reader()
                self.send_command("PING")
                if self._test_mode:
                    self.send_command("TEST:ON")
            except Exception as exc:
                self._serial = None
                self._port = None
                self._connected = False
                self._last_error = f"Could not open {target_port}: {exc}"

            return self.status()

    def _close_active_serial(self) -> None:
        self._running = False
        if self._serial is not None:
            try:
                self._serial.close()
            except Exception:
                pass
        self._serial = None
        self._connected = False
        self._port = None

    def disconnect(self) -> dict[str, Any]:
        """Cleanly close the active serial port and stop background reader."""
        with self._lock:
            self._auto_reconnect = False
            self._close_active_serial()
            self._log_line("SYS", "Disconnected by user")
        if self._thread and self._thread.is_alive() and self._thread is not threading.current_thread():
            self._thread.join(timeout=1.0)
        return self.status()

    def _start_reader(self) -> None:
        self._running = True
        self._thread = threading.Thread(target=self._read_loop, name="ArduinoSerialReader", daemon=True)
        self._thread.start()

    def _log_line(self, direction: str, text: str) -> None:
        self._serial_log.appendleft({
            "time": time.strftime("%H:%M:%S"),
            "dir": direction,
            "line": text,
        })

    def _read_loop(self) -> None:
        while self._running:
            ser = self._serial
            if ser is None:
                break
            try:
                raw = ser.readline()
                if not raw:
                    continue
                line = raw.decode("utf-8", errors="ignore").strip()
                if line:
                    self.process_line(line)
            except Exception as exc:
                with self._lock:
                    self._connected = False
                    self._last_error = f"USB disconnected: {exc}"
                    self._running = False
                    self._log_line("ERR", f"USB disconnected: {exc}")
                    try:
                        if self._serial:
                            self._serial.close()
                    except Exception:
                        pass
                    self._serial = None
                if self._on_event:
                    self._on_event("DISCONNECTED", {"error": str(exc)})
                break

    def process_line(self, line: str) -> dict[str, Any] | None:
        """
        Parse incoming serial protocol lines from Arduino Uno:
          - READY / PONG / HEARTBEAT
          - ZONE:1 .. ZONE:4 (or HIT:1 .. HIT:4)
          - FINISH
          - BTN:START | BTN:PAUSE | BTN:RESET
          - TEST:ZONE:1 .. TEST:ZONE:4 | TEST:FINISH | TEST_MODE:ON | TEST_MODE:OFF
        """
        clean = line.strip().upper()
        if not clean:
            return None

        with self._lock:
            self._last_seen = time.strftime("%Y-%m-%d %H:%M:%S")
            self._last_raw_line = clean
            self._log_line("RX", clean)

        event_type: str | None = None
        payload: dict[str, Any] = {"raw": clean, "source": "HARDWARE"}

        if clean in ("READY", "PONG", "HEARTBEAT"):
            event_type = "HEARTBEAT"
        elif clean.startswith("TEST:ZONE:"):
            try:
                z = int(clean.split(":", 2)[2].strip())
                if 1 <= z <= 4:
                    event_type = "TEST_ZONE_HIT"
                    payload["zone_number"] = z
                    payload["source"] = "ARDUINO_BENCH_TEST"
            except ValueError:
                return None
        elif clean == "TEST:FINISH":
            event_type = "TEST_FINISH"
            payload["source"] = "ARDUINO_BENCH_TEST"
        elif clean in ("TEST_MODE:ON", "TEST_MODE:OFF"):
            with self._lock:
                self._test_mode = clean.endswith(":ON")
            event_type = "TEST_MODE_CHANGED"
        elif clean.startswith("ZONE:") or clean.startswith("HIT:"):
            try:
                zone_num = int(clean.split(":", 1)[1].strip())
                if 1 <= zone_num <= 4:
                    event_type = "ZONE_HIT"
                    payload["zone_number"] = zone_num
            except ValueError:
                return None
        elif clean == "FINISH":
            event_type = "FINISH"
        elif clean.startswith("BTN:"):
            btn = clean.split(":", 1)[1].strip()
            if btn in ("START", "PAUSE", "RESET"):
                event_type = f"BTN_{btn}"

        if event_type and self._on_event:
            self._on_event(event_type, payload)

        return {"event": event_type, "payload": payload} if event_type else None

    def send_command(self, cmd: str) -> bool:
        """Send a control line (e.g., PING, TEST:ON, TEST:OFF) to Arduino Uno."""
        with self._lock:
            if not self._connected or self._serial is None:
                return False
            try:
                clean = cmd.strip()
                self._serial.write(f"{clean}\n".encode("utf-8"))
                self._log_line("TX", clean)
                return True
            except Exception as exc:
                self._last_error = str(exc)
                self._connected = False
                return False

    def status(self) -> dict[str, Any]:
        with self._lock:
            return {
                "pyserial_available": PYSERIAL_AVAILABLE,
                "connected": self._connected,
                "port": self._port,
                "preferred_port": self._preferred_port,
                "baud_rate": self._baud_rate,
                "auto_reconnect": self._auto_reconnect,
                "test_mode": self._test_mode,
                "last_seen": self._last_seen,
                "last_raw_line": self._last_raw_line,
                "last_error": self._last_error,
                "available_ports": self.list_ports(),
                "serial_log": list(self._serial_log),
            }
