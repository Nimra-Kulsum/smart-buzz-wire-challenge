"""
Core Game State Machine, Pause-Aware Timer, Mistake Tracker, and Hardware Simulation Engine.
Coordinates SQLite persistence, Laptop Audio playback, and Arduino USB Serial events.
"""

from __future__ import annotations

import threading
import time
import uuid
from collections import deque
from typing import Any

from backend.database.db import DatabaseManager, local_now_display
from backend.services.audio_service import AudioService

DIFFICULTY_LIMITS = {
    "Easy": 120.0,
    "Medium": 90.0,
    "Hard": 60.0,
}


def compute_accuracy(zone_count: int, mistake_count: int, result: str = "WIN") -> float:
    """
    Deterministic player accuracy percentage in [0.0, 100.0]:
      - 0 mistakes -> 100.0%
      - Scales smoothly with zone_count / (zone_count + mistake_count)
      - Aborted games return 0.0%
    """
    if result == "ABORTED":
        return 0.0
    denom = max(1, zone_count + max(0, mistake_count))
    return round(100.0 * zone_count / denom, 1)


class GameEngine:
    """Thread-safe controller for live Buzz Wire sessions and simulated hardware testing."""

    def __init__(self, db: DatabaseManager, audio: AudioService) -> None:
        self.db = db
        self.audio = audio
        self._lock = threading.RLock()

        # Live session runtime state
        self._status = "IDLE"  # IDLE, PLAYING, PAUSED, FINISHED
        self._active_game_id: int | None = None
        self._active_game_uuid: str | None = None
        self._player_id: int | None = None
        self._player_name: str | None = None
        self._player_code: str | None = None
        self._difficulty: str = "Medium"
        self._zone_count: int = int(self.db.get_setting("zone_count", "4") or "4")
        self._timer_mode: str = "ELAPSED"
        self._time_limit_seconds: float | None = DIFFICULTY_LIMITS["Medium"]
        self._accumulated_seconds: float = 0.0
        self._segment_start: float | None = None
        self._mistake_count: int = 0
        self._current_zone: int = 0  # 0 = Start/None, 1..4 = Zone, 5 = Finish
        self._zone_mistakes: dict[int, int] = {1: 0, 2: 0, 3: 0, 4: 0}
        self._last_result: str | None = None
        self._is_simulated: bool = False
        self._simulation_mode: bool = False
        self._selected_player_id: int | None = None
        self._selected_difficulty: str = "Medium"
        self._selected_zone_count: int = self._zone_count
        self._selected_timer_mode: str = "ELAPSED"
        self._last_mistake_ts: float = 0.0
        self._event_feed: deque[dict[str, Any]] = deque(maxlen=40)

    def set_selected_setup(
        self,
        player_id: int | None = None,
        difficulty: str = "Medium",
        zone_count: int = 4,
        timer_mode: str = "ELAPSED",
    ) -> None:
        with self._lock:
            if player_id is not None:
                self._selected_player_id = int(player_id)
            if difficulty in DIFFICULTY_LIMITS:
                self._selected_difficulty = difficulty
            if zone_count in (3, 4):
                self._selected_zone_count = zone_count
            if timer_mode in ("ELAPSED", "COUNTDOWN"):
                self._selected_timer_mode = timer_mode

    def _add_feed(self, event_type: str, message: str, level: str = "info", zone: int | None = None) -> None:
        self._event_feed.appendleft(
            {
                "timestamp": local_now_display(),
                "type": event_type,
                "message": message,
                "level": level,
                "zone_number": zone,
                "elapsed_seconds": round(self._current_elapsed(), 2),
            }
        )

    def _current_elapsed(self) -> float:
        if self._status == "PLAYING" and self._segment_start is not None:
            return self._accumulated_seconds + max(0.0, time.monotonic() - self._segment_start)
        return self._accumulated_seconds

    def set_simulation_mode(self, enabled: bool) -> bool:
        with self._lock:
            self._simulation_mode = bool(enabled)
            self._add_feed(
                "SIMULATION_MODE",
                f"Simulated Hardware Mode {'ENABLED' if self._simulation_mode else 'DISABLED'}.",
                "warning" if self._simulation_mode else "info",
            )
            return self._simulation_mode

    def start_game(
        self,
        player_id: int,
        difficulty: str = "Medium",
        zone_count: int | None = None,
        timer_mode: str = "ELAPSED",
        is_simulated: bool | None = None,
    ) -> dict[str, Any]:
        if difficulty not in DIFFICULTY_LIMITS:
            raise ValueError("Difficulty must be Easy, Medium, or Hard.")
        if timer_mode not in ("ELAPSED", "COUNTDOWN"):
            raise ValueError("timer_mode must be ELAPSED or COUNTDOWN.")

        with self._lock:
            # Close any dangling previous game as ABORTED before starting fresh
            if self._status in ("PLAYING", "PAUSED") and self._active_game_id is not None:
                self._finalize_active_game(result="ABORTED", play_victory=False)

            zc = int(zone_count if zone_count is not None else (self.db.get_setting("zone_count", "4") or "4"))
            if zc not in (3, 4):
                raise ValueError("zone_count must be 3 or 4.")

            with self.db.connection() as conn:
                player = conn.execute(
                    "SELECT id, player_code, name FROM players WHERE id = ?", (player_id,)
                ).fetchone()
                if not player:
                    raise ValueError(f"Player ID {player_id} not found.")

                sim_flag = int(self._simulation_mode if is_simulated is None else bool(is_simulated))
                source = "SIMULATION" if sim_flag else "HARDWARE"
                game_uuid = str(uuid.uuid4())[:12].upper()
                limit_sec = DIFFICULTY_LIMITS[difficulty] if timer_mode == "COUNTDOWN" else None
                start_ts = local_now_display()

                cur = conn.execute(
                    """
                    INSERT INTO games (
                        game_uuid, player_id, difficulty, zone_count, timer_mode,
                        time_limit_seconds, status, start_time, duration_seconds,
                        mistake_count, accuracy_percent, result, source, is_simulated
                    )
                    VALUES (?, ?, ?, ?, ?, ?, 'PLAYING', ?, 0.0, 0, 100.0, 'IN_PROGRESS', ?, ?)
                    """,
                    (game_uuid, player["id"], difficulty, zc, timer_mode, limit_sec, start_ts, source, sim_flag),
                )
                game_id = int(cur.lastrowid)

            self._status = "PLAYING"
            self._active_game_id = game_id
            self._active_game_uuid = game_uuid
            self._player_id = int(player["id"])
            self._player_name = str(player["name"])
            self._player_code = str(player["player_code"])
            self._difficulty = difficulty
            self._zone_count = zc
            self._timer_mode = timer_mode
            self._time_limit_seconds = limit_sec
            self._accumulated_seconds = 0.0
            self._segment_start = time.monotonic()
            self._mistake_count = 0
            self._current_zone = 1
            self._zone_mistakes = {1: 0, 2: 0, 3: 0, 4: 0}
            self._last_result = "IN_PROGRESS"
            self._is_simulated = bool(sim_flag)
            self._last_mistake_ts = 0.0

            self.audio.play("start")
            mode_lbl = "SIMULATED" if sim_flag else "LIVE"
            self._add_feed(
                "GAME_START",
                f"[{mode_lbl}] Started for {self._player_name} ({self._player_code}) • {difficulty} ({zc} Zones).",
                "success",
                zone=1,
            )
            return self.get_live_state()

    def pause_game(self) -> dict[str, Any]:
        with self._lock:
            if self._status != "PLAYING" or self._active_game_id is None:
                raise ValueError("No active playing game to pause.")
            self._accumulated_seconds = self._current_elapsed()
            self._segment_start = None
            self._status = "PAUSED"
            with self.db.connection() as conn:
                conn.execute(
                    "UPDATE games SET status = 'PAUSED', duration_seconds = ? WHERE id = ?",
                    (round(self._accumulated_seconds, 2), self._active_game_id),
                )
            self._add_feed("GAME_PAUSED", "Game paused — timer frozen.", "warning")
            return self.get_live_state()

    def resume_game(self) -> dict[str, Any]:
        with self._lock:
            if self._status != "PAUSED" or self._active_game_id is None:
                raise ValueError("Game is not currently paused.")
            self._segment_start = time.monotonic()
            self._status = "PLAYING"
            with self.db.connection() as conn:
                conn.execute(
                    "UPDATE games SET status = 'PLAYING' WHERE id = ?",
                    (self._active_game_id,),
                )
            self._add_feed("GAME_RESUMED", "Game resumed — timer running.", "info")
            return self.get_live_state()

    def record_mistake(self, zone_number: int, source: str = "HARDWARE") -> dict[str, Any]:
        with self._lock:
            if self._status != "PLAYING" or self._active_game_id is None:
                return {"ignored": True, "reason": "No active PLAYING game.", "state": self.get_live_state()}

            if not (1 <= zone_number <= self._zone_count):
                raise ValueError(f"zone_number must be between 1 and {self._zone_count}.")

            now_mono = time.monotonic()
            if (now_mono - self._last_mistake_ts) < 0.45:
                return {"ignored": True, "reason": "Debounced duplicate trigger.", "state": self.get_live_state()}
            self._last_mistake_ts = now_mono

            elapsed = round(self._current_elapsed(), 2)
            self._mistake_count += 1
            self._current_zone = zone_number
            self._zone_mistakes[zone_number] = self._zone_mistakes.get(zone_number, 0) + 1
            acc = compute_accuracy(self._zone_count, self._mistake_count, "IN_PROGRESS")

            with self.db.connection() as conn:
                zrow = conn.execute(
                    "SELECT zone_name FROM zones WHERE zone_number = ?", (zone_number,)
                ).fetchone()
                zname = zrow["zone_name"] if zrow else f"Zone {zone_number}"
                conn.execute(
                    """
                    INSERT INTO mistake_events (game_id, zone_number, zone_name, elapsed_seconds, recorded_at, is_simulated)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (self._active_game_id, zone_number, zname, elapsed, local_now_display(), int(self._is_simulated)),
                )
                conn.execute(
                    """
                    UPDATE games
                    SET mistake_count = ?, accuracy_percent = ?, duration_seconds = ?
                    WHERE id = ?
                    """,
                    (self._mistake_count, acc, elapsed, self._active_game_id),
                )

            self.audio.play("mistake")
            self._add_feed(
                "MISTAKE",
                f"Mistake #{self._mistake_count} in {zname} at {elapsed:.2f}s ({source}).",
                "danger",
                zone=zone_number,
            )
            return {"ignored": False, "zone_name": zname, "state": self.get_live_state()}

    def _finalize_active_game(self, result: str = "WIN", play_victory: bool = True) -> dict[str, Any]:
        elapsed = round(self._current_elapsed(), 2)
        self._accumulated_seconds = elapsed
        self._segment_start = None
        acc = compute_accuracy(self._zone_count, self._mistake_count, result)
        db_status = "ABORTED" if result == "ABORTED" else "FINISHED"
        finish_ts = local_now_display()

        if self._active_game_id is not None:
            with self.db.connection() as conn:
                conn.execute(
                    """
                    UPDATE games
                    SET status = ?, finish_time = ?, duration_seconds = ?,
                        mistake_count = ?, accuracy_percent = ?, result = ?
                    WHERE id = ?
                    """,
                    (db_status, finish_ts, elapsed, self._mistake_count, acc, result, self._active_game_id),
                )

        self._status = "FINISHED"
        self._last_result = result
        if result == "WIN":
            self._current_zone = self._zone_count + 1
            if play_victory:
                self.audio.play("victory")
            self._add_feed(
                "GAME_FINISHED",
                f"FINISH! {self._player_name} completed in {elapsed:.2f}s with {self._mistake_count} mistake(s) ({acc}% accuracy).",
                "success",
            )
        elif result == "TIMEOUT":
            self.audio.play("mistake")
            self._add_feed("GAME_TIMEOUT", f"Time limit expired at {elapsed:.2f}s.", "danger")
        else:
            self._add_feed("GAME_ABORTED", f"Game aborted at {elapsed:.2f}s.", "warning")

        return self.get_live_state()

    def finish_game(self, result: str = "WIN") -> dict[str, Any]:
        if result not in ("WIN", "TIMEOUT", "ABORTED"):
            raise ValueError("Result must be WIN, TIMEOUT, or ABORTED.")
        with self._lock:
            if self._status not in ("PLAYING", "PAUSED") or self._active_game_id is None:
                raise ValueError("No active game to finish.")
            return self._finalize_active_game(result=result, play_victory=(result == "WIN"))

    def reset_game(self) -> dict[str, Any]:
        with self._lock:
            if self._status in ("PLAYING", "PAUSED") and self._active_game_id is not None:
                self._finalize_active_game(result="ABORTED", play_victory=False)
            self._status = "IDLE"
            self._active_game_id = None
            self._active_game_uuid = None
            self._accumulated_seconds = 0.0
            self._segment_start = None
            self._mistake_count = 0
            self._current_zone = 0
            self._zone_mistakes = {1: 0, 2: 0, 3: 0, 4: 0}
            self._last_result = None
            self._add_feed("RESET", "Arena reset and ready for next player.", "info")
            return self.get_live_state()

    def handle_serial_event(self, event_type: str, payload: dict[str, Any]) -> None:
        """Callback invoked by ArduinoSerialService when USB messages arrive."""
        with self._lock:
            if event_type == "ZONE_HIT":
                zone_num = int(payload["zone_number"])
                self.record_mistake(zone_num, source="HARDWARE")
            elif event_type == "FINISH":
                if self._status == "PLAYING":
                    self.finish_game(result="WIN")
            elif event_type == "TEST_ZONE_HIT":
                zone_num = int(payload["zone_number"])
                self.audio.play("mistake")
                self._add_feed(
                    "BENCH_TEST_ZONE",
                    f"[ARDUINO BENCH TEST] Pin D{zone_num + 1} (Zone {zone_num}) contact detected — NOT saved to DB.",
                    "warning",
                    zone=zone_num,
                )
            elif event_type == "TEST_FINISH":
                self.audio.play("victory")
                self._add_feed(
                    "BENCH_TEST_FINISH",
                    "[ARDUINO BENCH TEST] Pin D6 (Finish Pad) contact detected — NOT saved to DB.",
                    "success",
                )
            elif event_type == "BTN_START":
                if self._status in ("IDLE", "FINISHED") and self._selected_player_id is not None:
                    self.start_game(
                        player_id=self._selected_player_id,
                        difficulty=self._selected_difficulty,
                        zone_count=self._selected_zone_count,
                        timer_mode=self._selected_timer_mode,
                        is_simulated=False,
                    )
                else:
                    self._add_feed("BTN_START", "Physical START pressed (select a player first if IDLE).", "info")
            elif event_type == "BTN_PAUSE":
                if self._status == "PLAYING":
                    self.pause_game()
                elif self._status == "PAUSED":
                    self.resume_game()
            elif event_type == "BTN_RESET":
                self.reset_game()
            elif event_type == "DISCONNECTED":
                self._add_feed(
                    "ARDUINO_DISCONNECTED",
                    f"Arduino USB disconnected ({payload.get('error', 'port closed')}).",
                    "danger",
                )
            elif event_type == "HEARTBEAT":
                pass

    def get_live_state(self) -> dict[str, Any]:
        with self._lock:
            elapsed = round(self._current_elapsed(), 2)
            # Auto-timeout check when COUNTDOWN mode reaches limit
            if (
                self._status == "PLAYING"
                and self._timer_mode == "COUNTDOWN"
                and self._time_limit_seconds is not None
                and elapsed >= self._time_limit_seconds
            ):
                self._finalize_active_game(result="TIMEOUT", play_victory=False)
                elapsed = round(self._accumulated_seconds, 2)

            remaining = (
                round(max(0.0, self._time_limit_seconds - elapsed), 2)
                if self._timer_mode == "COUNTDOWN" and self._time_limit_seconds is not None
                else None
            )
            zones = self.db.get_zones(self._zone_count)
            for z in zones:
                znum = z["zone_number"]
                z["session_mistakes"] = self._zone_mistakes.get(znum, 0)
                z["is_current"] = (self._current_zone == znum and self._status in ("PLAYING", "PAUSED"))

            return {
                "status": self._status,
                "active_game_id": self._active_game_id,
                "active_game_uuid": self._active_game_uuid,
                "player_id": self._player_id,
                "player_name": self._player_name,
                "player_code": self._player_code,
                "difficulty": self._difficulty,
                "zone_count": self._zone_count,
                "timer_mode": self._timer_mode,
                "time_limit_seconds": self._time_limit_seconds,
                "elapsed_seconds": elapsed,
                "remaining_seconds": remaining,
                "mistake_count": self._mistake_count,
                "accuracy_percent": compute_accuracy(
                    self._zone_count, self._mistake_count, self._last_result or "IN_PROGRESS"
                ),
                "current_zone": self._current_zone,
                "result": self._last_result,
                "is_simulated": self._is_simulated,
                "simulation_mode": self._simulation_mode,
                "zones": zones,
                "event_feed": list(self._event_feed),
            }
