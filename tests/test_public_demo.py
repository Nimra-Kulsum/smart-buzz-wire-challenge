"""
Automated tests for the isolated Public Demo Dashboard (public_demo/).
Verifies all pages, read-only sample APIs, CSV export, difficulty filters,
and strict isolation from local DB, serial ports, and write routes.
"""

from __future__ import annotations

import pytest

from public_demo.app import app as demo_app


@pytest.fixture()
def client():
    demo_app.config["TESTING"] = True
    with demo_app.test_client() as c:
        yield c


def test_public_demo_pages_render_without_login(client):
    for path in ["/", "/live", "/players", "/analytics", "/leaderboard", "/history", "/reports", "/results", "/results/1"]:
        resp = client.get(path)
        assert resp.status_code == 200, f"Demo page {path} failed"
        html = resp.get_data(as_text=True)
        assert "PUBLIC DEMO" in html or "SAMPLE" in html


def test_public_demo_apis_and_safety(client):
    health = client.get("/api/health").get_json()
    assert health["mode"] == "PUBLIC_DEMO"
    assert health["hardware_exposed"] is False

    ov = client.get("/api/overview").get_json()
    assert ov["is_demo"] is True
    assert ov["total_players"] == 6
    assert ov["total_completed"] > 0

    an = client.get("/api/analytics").get_json()
    assert an["is_demo"] is True
    assert len(an["mistakes_by_zone"]) == 4
    assert an["most_challenging_zone"]["mistake_count"] > 0

    lb_hard = client.get("/api/leaderboard?difficulty=Hard&sort_by=fastest").get_json()["leaderboard"]
    assert len(lb_hard) > 0 and lb_hard[0]["rank"] == 1

    players = client.get("/api/players?search=DEMO-001").get_json()["players"]
    assert len(players) == 1 and players[0]["player_code"] == "DEMO-001"

    csv_resp = client.get("/api/export/csv")
    assert csv_resp.status_code == 200
    assert "SAMPLE / DEMO" in csv_resp.get_data(as_text=True)

    # Ensure no mutating API or Arduino endpoints exist on public demo
    assert client.post("/api/players", json={"name": "Hacker"}).status_code == 405
    assert client.get("/api/arduino/status").status_code == 404
