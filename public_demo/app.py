"""
Public Demo Flask Application for the Smart Buzz Wire Challenge System.
Completely isolated from local laptop files, local SQLite database, and Arduino serial ports.
Serves read-only SAMPLE / DEMO data plus an interactive browser-based game demonstration.
"""

from __future__ import annotations

import os
from flask import Flask, Response, jsonify, render_template, request

try:
    from public_demo import demo_data
except ImportError:
    import demo_data  # When deployed with public_demo/ as repository root

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
)


# ----------------------------------------------------------------------
# PUBLIC DEMO HTML PAGES (NO LOGIN REQUIRED)
# ----------------------------------------------------------------------
@app.get("/")
def page_overview():
    return render_template("overview.html", active_page="overview", page_title="Overview (Public Demo)")


@app.get("/live")
def page_live():
    return render_template("live.html", active_page="live", page_title="Interactive Demo Game")


@app.get("/players")
def page_players():
    return render_template("players.html", active_page="players", page_title="Demo Players")


@app.get("/analytics")
def page_analytics():
    return render_template("analytics.html", active_page="analytics", page_title="Demo Analytics")


@app.get("/leaderboard")
def page_leaderboard():
    return render_template("leaderboard.html", active_page="leaderboard", page_title="Demo Leaderboard")


@app.get("/history")
def page_history():
    return render_template("history.html", active_page="history", page_title="Demo Game History")


@app.get("/reports")
def page_reports():
    return render_template("reports.html", active_page="reports", page_title="Sample Reports & CSV")


@app.get("/results")
@app.get("/results/<int:game_id>")
def page_results(game_id: int | None = None):
    return render_template("results.html", active_page="results", page_title="Sample Game Result", game_id=game_id)


# ----------------------------------------------------------------------
# READ-ONLY DEMO REST APIs (NO LOCAL DB / NO SERIAL PORTS EXPOSED)
# ----------------------------------------------------------------------
@app.get("/api/health")
def api_health():
    return jsonify({"status": "ok", "mode": "PUBLIC_DEMO", "hardware_exposed": False})


@app.get("/api/overview")
def api_overview():
    return jsonify(demo_data.get_overview())


@app.get("/api/players")
def api_players():
    q = request.args.get("search", "")
    return jsonify({"players": demo_data.list_players(search=q)})


@app.get("/api/players/<int:player_id>")
def api_player_detail(player_id: int):
    prof = demo_data.get_player_profile(player_id)
    if not prof:
        return jsonify({"error": "Demo player not found"}), 404
    return jsonify(prof)


@app.get("/api/players/compare")
def api_players_compare():
    raw_ids = request.args.get("ids", "")
    try:
        ids = [int(x) for x in raw_ids.split(",") if x.strip()]
    except ValueError:
        return jsonify({"error": "Invalid player IDs"}), 400
    return jsonify({"comparison": demo_data.compare_players(ids)})


@app.get("/api/analytics")
def api_analytics():
    return jsonify(demo_data.get_analytics())


@app.get("/api/leaderboard")
def api_leaderboard():
    diff = request.args.get("difficulty", "All")
    sort_by = request.args.get("sort_by", "overall")
    return jsonify({"leaderboard": demo_data.get_leaderboard(difficulty=diff, sort_by=sort_by)})


@app.get("/api/history")
def api_history():
    diff = request.args.get("difficulty", "All")
    result = request.args.get("result", "All")
    search = request.args.get("search", "")
    return jsonify({"history": demo_data.get_history(difficulty=diff, result=result, search=search)})


@app.get("/api/results/latest")
def api_result_latest():
    return jsonify({"result": demo_data.get_game_result(None)})


@app.get("/api/results/<int:game_id>")
def api_result_by_id(game_id: int):
    res = demo_data.get_game_result(game_id)
    if not res:
        return jsonify({"error": "Demo game not found"}), 404
    return jsonify({"result": res})


@app.get("/api/export/csv")
def api_export_csv():
    pid_raw = request.args.get("player_id")
    pid = int(pid_raw) if pid_raw and pid_raw.isdigit() else None
    csv_text = demo_data.export_csv(player_id=pid)
    return Response(
        csv_text,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=buzz_wire_public_demo_report.csv"},
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5050"))
    app.run(host="0.0.0.0", port=port, debug=False)
