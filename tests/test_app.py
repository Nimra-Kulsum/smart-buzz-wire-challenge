"""
Automated test suite for the Data-Driven Buzz Wire Challenge System.
Tests SQLite schema, player management, game state machine, pause timer,
Arduino serial protocol parsing, analytics, leaderboard, CSV export, and all 8 dashboard pages.
"""

from __future__ import annotations

import os
import time
import pytest

from backend.app import create_app


@pytest.fixture()
def client(tmp_path):
    db_file = os.path.join(str(tmp_path), "test_buzz_wire.db")
    app = create_app(db_path=db_file, init_audio=False)
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client, app


def test_all_dashboard_pages_render(client):
    c, _ = client
    for path in ["/", "/live", "/players", "/analytics", "/leaderboard", "/history", "/reports", "/results"]:
        resp = c.get(path)
        assert resp.status_code == 200, f"Page {path} failed with {resp.status_code}"


def test_player_management_and_validation(client):
    c, _ = client
    # Reject empty/short player name
    bad = c.post("/api/players", json={"name": "A"})
    assert bad.status_code == 400

    # Register two players
    r1 = c.post("/api/players", json={"name": "Aarav Verma", "email_or_tag": "Team A"})
    r2 = c.post("/api/players", json={"name": "Diya Nair", "email_or_tag": "Team B"})
    assert r1.status_code == 201 and r2.status_code == 201
    p1 = r1.get_json()["player"]
    p2 = r2.get_json()["player"]
    assert p1["player_code"] == "BW-0001"
    assert p2["player_code"] == "BW-0002"

    # Search
    srch = c.get("/api/players?search=Diya").get_json()["players"]
    assert len(srch) == 1 and srch[0]["name"] == "Diya Nair"

    # Compare
    cmp_res = c.get(f"/api/players/compare?ids={p1['id']},{p2['id']}").get_json()["comparison"]
    assert len(cmp_res) == 2


def test_game_lifecycle_pause_and_mistakes(client):
    c, _ = client
    p = c.post("/api/players", json={"name": "Kiran Rao"}).get_json()["player"]

    # Enable simulation mode
    sim = c.post("/api/simulation/mode", json={"enabled": True}).get_json()
    assert sim["simulation_mode"] is True

    # Start Medium 4-zone game
    start = c.post("/api/game/start", json={
        "player_id": p["id"],
        "difficulty": "Medium",
        "zone_count": 4,
        "timer_mode": "ELAPSED",
    })
    assert start.status_code == 201
    live = start.get_json()["live"]
    assert live["status"] == "PLAYING"
    assert live["is_simulated"] is True

    time.sleep(0.15)
    # Hit Zone 2
    hit1 = c.post("/api/simulation/zone/2").get_json()
    assert hit1["ignored"] is False
    assert hit1["state"]["mistake_count"] == 1

    # Pause and verify timer stays frozen
    paused = c.post("/api/game/pause").get_json()["live"]
    assert paused["status"] == "PAUSED"
    frozen_time = paused["elapsed_seconds"]
    time.sleep(0.2)
    still_paused = c.get("/api/game/live").get_json()["live"]
    assert abs(still_paused["elapsed_seconds"] - frozen_time) < 0.02

    # Resume and finish
    resumed = c.post("/api/game/resume").get_json()["live"]
    assert resumed["status"] == "PLAYING"
    fin = c.post("/api/simulation/finish").get_json()["live"]
    assert fin["status"] == "FINISHED"
    assert fin["result"] == "WIN"
    assert fin["mistake_count"] == 1
    assert fin["accuracy_percent"] == 80.0  # 4 / (4 + 1) * 100

    # Check Overview, Analytics, Leaderboard, History, Result, CSV
    ov = c.get("/api/overview").get_json()
    assert ov["total_players"] == 1
    assert ov["total_completed"] == 1
    assert ov["total_mistakes"] == 1
    assert ov["best_player"]["name"] == "Kiran Rao"

    an = c.get("/api/analytics").get_json()
    assert an["most_challenging_zone"]["zone_number"] == 2
    assert an["most_challenging_zone"]["mistake_count"] == 1

    lb = c.get("/api/leaderboard?difficulty=Medium&sort_by=fastest").get_json()["leaderboard"]
    assert len(lb) == 1 and lb[0]["rank"] == 1

    csv_resp = c.get("/api/export/csv")
    assert csv_resp.status_code == 200
    assert "Kiran Rao" in csv_resp.get_data(as_text=True)

    res_page = c.get(f"/api/results/{fin['active_game_id']}").get_json()["result"]
    assert res_page["game"]["mistake_count"] == 1
    assert len(res_page["mistakes"]) == 1


def test_three_zone_validation_and_reset(client):
    c, _ = client
    p = c.post("/api/players", json={"name": "Meera Das"}).get_json()["player"]
    c.post("/api/game/start", json={"player_id": p["id"], "difficulty": "Easy", "zone_count": 3})

    # Zone 4 must be rejected on a 3-zone setup
    bad_z = c.post("/api/simulation/zone/4")
    assert bad_z.status_code == 400

    # Reset aborts active game cleanly
    rst = c.post("/api/game/reset").get_json()["live"]
    assert rst["status"] == "IDLE"
    hist = c.get("/api/history").get_json()["history"]
    assert hist[0]["result"] == "ABORTED"


def test_arduino_serial_parser_and_hardware_honesty(client):
    c, app = client
    svc = app.extensions["buzz_services"]
    serial_svc = svc["serial"]

    # Must never pretend hardware is connected when no USB device is attached
    assert serial_svc.status()["connected"] is False

    # Create player & start hardware-mode game
    p = c.post("/api/players", json={"name": "Rohan Kulkarni"}).get_json()["player"]
    c.post("/api/game/start", json={
        "player_id": p["id"],
        "difficulty": "Hard",
        "zone_count": 4,
        "is_simulated": False,
    })

    # Simulate incoming Arduino serial protocol lines directly through parser
    serial_svc.process_line("READY")
    serial_svc.process_line("ZONE:3")
    time.sleep(0.5)  # exceed 450ms debounce guard
    serial_svc.process_line("ZONE:4")
    serial_svc.process_line("FINISH")

    ov = c.get("/api/overview?scope=hardware").get_json()
    assert ov["total_completed"] == 1
    assert ov["total_mistakes"] == 2

    # Simulated cleanup leaves hardware records untouched
    c.post("/api/simulation/clear")
    ov_after = c.get("/api/overview?scope=hardware").get_json()
    assert ov_after["total_completed"] == 1


def test_audio_volume_bounds(client):
    c, _ = client
    resp = c.post("/api/audio/volume", json={"volume_percent": 65, "muted": False})
    assert resp.status_code == 200
    assert resp.get_json()["volume_percent"] == 65
