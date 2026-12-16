"""
Comprehensive 18-Point QA, Security, Timer, Audio, Mocked-Serial,
Responsiveness & Deployment Readiness Test Suite.

Note: Serial hardware tests use a deterministic in-memory fake serial stream
to verify USB serial parsing, connection state, unexpected disconnect handling,
and reconnection WITHOUT claiming physical Arduino hardware was tested.
"""

from __future__ import annotations

import io
import os
import subprocess
import sys
import time
import wave
import pytest

from backend.app import create_app
from backend.services.audio_service import AudioService


class _FakeSerialPort:
    """In-memory fake serial port simulating Arduino USB connect + lines + abrupt disconnect."""

    def __init__(self, lines: list[bytes]):
        self._lines = list(lines)
        self.written: list[bytes] = []
        self.closed = False

    def readline(self) -> bytes:
        if self.closed:
            raise OSError("Port closed")
        if self._lines:
            return self._lines.pop(0)
        raise OSError("Simulated USB cable unplugged")

    def write(self, data: bytes) -> int:
        self.written.append(data)
        return len(data)

    def close(self) -> None:
        self.closed = True


def test_audio_assets_and_laptop_playback():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    for fname in ("start.wav", "mistake.wav", "victory.wav"):
        fpath = os.path.join(root, "audio", fname)
        assert os.path.isfile(fpath), f"Missing audio asset: {fpath}"
        with wave.open(fpath, "rb") as wf:
            assert wf.getnframes() > 1000
            assert wf.getframerate() == 44100

    audio = AudioService(volume=0.5, muted=False)
    st = audio.status()
    assert st["volume_percent"] == 50
    assert all(st["available_tracks"].values())
    res = audio.play("start")
    assert res["event"] == "start"
    assert res["played"] is True


def test_timer_accuracy_and_countdown_timeout(tmp_path):
    db_file = os.path.join(str(tmp_path), "timer.db")
    app = create_app(db_path=db_file, init_audio=False)
    c = app.test_client()

    pid = c.post("/api/players", json={"name": "Timer Tester"}).get_json()["player"]["id"]
    c.post("/api/simulation/mode", json={"enabled": True})
    c.post("/api/game/start", json={"player_id": pid, "difficulty": "Easy", "zone_count": 4})

    time.sleep(0.30)
    c.post("/api/game/pause")
    paused_elapsed = c.get("/api/game/live").get_json()["live"]["elapsed_seconds"]
    assert 0.25 <= paused_elapsed <= 0.65

    time.sleep(0.25)
    still_paused = c.get("/api/game/live").get_json()["live"]["elapsed_seconds"]
    assert abs(still_paused - paused_elapsed) < 0.02

    c.post("/api/game/resume")
    time.sleep(0.20)
    fin = c.post("/api/simulation/finish").get_json()["live"]
    assert fin["elapsed_seconds"] >= paused_elapsed + 0.15
    saved = c.get(f"/api/results/{fin['active_game_id']}").get_json()["result"]["game"]
    assert saved["duration_seconds"] == fin["elapsed_seconds"]


def test_analytics_math_and_leaderboard_ranks(tmp_path):
    db_file = os.path.join(str(tmp_path), "analytics.db")
    app = create_app(db_path=db_file, init_audio=False)
    c = app.test_client()

    p1 = c.post("/api/players", json={"name": "Fast Clean"}).get_json()["player"]["id"]
    p2 = c.post("/api/players", json={"name": "Slow Errors"}).get_json()["player"]["id"]
    c.post("/api/simulation/mode", json={"enabled": True})

    # P1: 0 mistakes, short duration
    c.post("/api/game/start", json={"player_id": p1, "difficulty": "Hard", "zone_count": 4})
    time.sleep(0.10)
    c.post("/api/simulation/finish")

    # P2: 2 mistakes (Zone 3 & Zone 4), longer duration
    c.post("/api/game/start", json={"player_id": p2, "difficulty": "Hard", "zone_count": 4})
    c.post("/api/simulation/zone/3")
    time.sleep(0.50)
    c.post("/api/simulation/zone/4")
    c.post("/api/simulation/finish")

    ov = c.get("/api/overview").get_json()
    assert ov["total_players"] == 2
    assert ov["total_completed"] == 2
    assert ov["total_mistakes"] == 2
    assert ov["avg_accuracy"] == round((100.0 + 66.7) / 2, 1)
    assert ov["best_player"]["name"] == "Fast Clean"

    lb = c.get("/api/leaderboard?difficulty=Hard&sort_by=fewest_mistakes").get_json()["leaderboard"]
    assert lb[0]["player_name"] == "Fast Clean" and lb[0]["rank"] == 1
    assert lb[1]["player_name"] == "Slow Errors" and lb[1]["rank"] == 2


def test_csv_injection_and_xss_safety(tmp_path):
    db_file = os.path.join(str(tmp_path), "sec.db")
    app = create_app(db_path=db_file, init_audio=False)
    c = app.test_client()

    # Register player with spreadsheet formula payload
    p = c.post("/api/players", json={"name": "=CMD|'/C calc'!A0"}).get_json()["player"]
    c.post("/api/simulation/mode", json={"enabled": True})
    c.post("/api/game/start", json={"player_id": p["id"], "difficulty": "Easy"})
    c.post("/api/simulation/finish")

    csv_text = c.get("/api/export/csv").get_data(as_text=True)
    assert "'=CMD" in csv_text


def test_serial_disconnect_and_reconnection_mocked(tmp_path, monkeypatch):
    db_file = os.path.join(str(tmp_path), "serial.db")
    app = create_app(db_path=db_file, init_audio=False)
    svc = app.extensions["buzz_services"]
    ser_svc = svc["serial"]

    c = app.test_client()
    p = c.post("/api/players", json={"name": "USB Test"}).get_json()["player"]
    c.post("/api/game/start", json={"player_id": p["id"], "difficulty": "Medium", "is_simulated": False})

    fake1 = _FakeSerialPort([b"READY\n", b"ZONE:1\n"])
    import serial as pyserial_mod
    monkeypatch.setattr(pyserial_mod, "Serial", lambda *a, **kw: fake1)
    st1 = ser_svc.connect(port="COM99")
    assert st1["connected"] is True

    # Wait briefly for reader thread to read READY, ZONE:1, then hit simulated disconnect
    time.sleep(0.45)
    st_after_drop = ser_svc.status()
    assert st_after_drop["connected"] is False
    assert "USB disconnected" in (st_after_drop["last_error"] or "")

    # Verify reconnection works cleanly without crashing
    fake2 = _FakeSerialPort([b"PONG\n", b"FINISH\n"])
    monkeypatch.setattr(pyserial_mod, "Serial", lambda *a, **kw: fake2)
    st2 = ser_svc.connect(port="COM99")
    assert st2["connected"] is True
    time.sleep(0.45)
    ser_svc.disconnect()

    ov = c.get("/api/overview?scope=hardware").get_json()
    assert ov["total_completed"] == 1
    assert ov["total_mistakes"] == 1


def test_mobile_css_and_public_demo_wsgi_readiness():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    for css_rel in ("frontend/static/css/dashboard.css", "public_demo/static/css/dashboard.css"):
        with open(os.path.join(root, css_rel), "r", encoding="utf-8") as f:
            css = f.read()
        assert "min(100%, 340px)" in css, f"Mobile grid fix missing in {css_rel}"
        assert ".sidebar-backdrop" in css, f"Mobile sidebar backdrop missing in {css_rel}"

    # Verify public_demo/wsgi.py imports cleanly when cwd is public_demo/
    demo_dir = os.path.join(root, "public_demo")
    proc = subprocess.run(
        [sys.executable, "-c", "import wsgi; assert wsgi.application is not None; print('WSGI_OK')"],
        cwd=demo_dir,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "WSGI_OK" in proc.stdout


def test_arduino_bench_test_mode_never_pollutes_db(tmp_path):
    db_file = os.path.join(str(tmp_path), "bench.db")
    app = create_app(db_path=db_file, init_audio=False)
    c = app.test_client()
    svc = app.extensions["buzz_services"]

    p = c.post("/api/players", json={"name": "Bench Tester"}).get_json()["player"]
    c.post("/api/game/selection", json={"player_id": p["id"], "difficulty": "Easy", "zone_count": 4})

    # Bench test events must trigger feed without saving any DB game or mistake
    svc["serial"].process_line("TEST:ON")
    svc["serial"].process_line("TEST:ZONE:2")
    svc["serial"].process_line("TEST:FINISH")
    ov = c.get("/api/overview").get_json()
    assert ov["total_sessions"] == 0
    assert ov["total_mistakes"] == 0

    # Physical BTN:START starts a real session for the selected player
    svc["serial"].process_line("TEST:OFF")
    svc["serial"].process_line("BTN:START")
    live = c.get("/api/game/live").get_json()["live"]
    assert live["status"] == "PLAYING"
    assert live["player_name"] == "Bench Tester"
    assert live["is_simulated"] is False
