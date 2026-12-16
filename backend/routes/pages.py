"""
Flask HTML page routes for the 7-page Data-Driven Buzz Wire Dashboard + Results view.
"""

from __future__ import annotations

from flask import Blueprint, render_template

pages_bp = Blueprint("pages", __name__)


@pages_bp.get("/")
def overview():
    return render_template("overview.html", active_page="overview", page_title="Overview")


@pages_bp.get("/live")
def live_game():
    return render_template("live.html", active_page="live", page_title="Live Game")


@pages_bp.get("/players")
def players():
    return render_template("players.html", active_page="players", page_title="Player Management")


@pages_bp.get("/analytics")
def analytics():
    return render_template("analytics.html", active_page="analytics", page_title="Analytics")


@pages_bp.get("/leaderboard")
def leaderboard():
    return render_template("leaderboard.html", active_page="leaderboard", page_title="Leaderboard")


@pages_bp.get("/history")
def history():
    return render_template("history.html", active_page="history", page_title="Game History")


@pages_bp.get("/reports")
def reports():
    return render_template("reports.html", active_page="reports", page_title="Reports & Export")


@pages_bp.get("/results")
@pages_bp.get("/results/<int:game_id>")
def results(game_id: int | None = None):
    return render_template(
        "results.html",
        active_page="results",
        page_title="Game Results",
        game_id=game_id,
    )
