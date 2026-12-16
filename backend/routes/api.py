"""
Flask REST API Blueprint for Data-Driven Buzz Wire Challenge System.
Provides strictly validated endpoints for Players, Live Game, Arduino USB Serial,
Audio Control, Analytics, Leaderboard, History, Simulation, and CSV Export.
"""

from __future__ import annotations

from flask import Blueprint, Response, current_app, jsonify, request


api_bp = Blueprint("api", __name__, url_prefix="/api")


def _services():
    return current_app.extensions["buzz_services"]


@api_bp.get("/health")
def health():
    svc = _services()
    return jsonify({
        "status": "ok",
        "arduino": svc["serial"].status(),
        "audio": svc["audio"].status(),
        "live": svc["engine"].get_live_state(),
    })


# ----------------------------------------------------------------------
# SETTINGS & HARDWARE (ARDUINO USB SERIAL + AUDIO)
# ----------------------------------------------------------------------
@api_bp.get("/settings")
def get_settings():
    svc = _services()
    return jsonify({
        "settings": svc["db"].get_all_settings(),
        "arduino": svc["serial"].status(),
        "audio": svc["audio"].status(),
    })


@api_bp.post("/settings")
def update_settings():
    svc = _services()
    data = request.get_json(silent=True) or {}
    if "zone_count" in data:
        try:
            zc = int(data["zone_count"])
        except (TypeError, ValueError):
            return jsonify({"error": "zone_count must be 3 or 4"}), 400
        if zc not in (3, 4):
            return jsonify({"error": "zone_count must be 3 or 4"}), 400
        svc["db"].set_setting("zone_count", zc)
    return jsonify({"settings": svc["db"].get_all_settings()})


@api_bp.get("/arduino/status")
def arduino_status():
    return jsonify(_services()["serial"].status())


@api_bp.post("/arduino/connect")
def arduino_connect():
    svc = _services()
    data = request.get_json(silent=True) or {}
    port = str(data.get("port", "AUTO")).strip() or "AUTO"
    baud = int(data.get("baud_rate", svc["db"].get_setting("serial_baud", "115200") or 115200))
    svc["db"].set_setting("serial_port", port)
    status = svc["serial"].connect(port=port, baud_rate=baud)
    return jsonify(status)


@api_bp.post("/arduino/disconnect")
def arduino_disconnect():
    return jsonify(_services()["serial"].disconnect())


@api_bp.post("/arduino/test-mode")
def arduino_test_mode():
    data = request.get_json(silent=True) or {}
    enabled = bool(data.get("enabled", False))
    return jsonify(_services()["serial"].set_test_mode(enabled))


@api_bp.post("/arduino/auto-reconnect")
def arduino_auto_reconnect():
    data = request.get_json(silent=True) or {}
    enabled = bool(data.get("enabled", False))
    return jsonify({"auto_reconnect": _services()["serial"].set_auto_reconnect(enabled)})


@api_bp.post("/arduino/ping")
def arduino_ping():
    sent = _services()["serial"].send_command("PING")
    return jsonify({"sent": sent, "arduino": _services()["serial"].status()})


@api_bp.post("/game/selection")
def set_game_selection():
    data = request.get_json(silent=True) or {}
    pid = int(data["player_id"]) if data.get("player_id") else None
    diff = str(data.get("difficulty", "Medium"))
    zc = int(data.get("zone_count", 4))
    tm = str(data.get("timer_mode", "ELAPSED"))
    _services()["engine"].set_selected_setup(player_id=pid, difficulty=diff, zone_count=zc, timer_mode=tm)
    return jsonify({"ok": True})


@api_bp.post("/audio/volume")
def audio_volume():
    svc = _services()
    data = request.get_json(silent=True) or {}
    if "volume_percent" in data:
        try:
            pct = float(data["volume_percent"])
        except (TypeError, ValueError):
            return jsonify({"error": "volume_percent must be 0..100"}), 400
        vol = max(0.0, min(1.0, pct / 100.0))
        svc["audio"].set_volume(vol)
        svc["db"].set_setting("audio_volume", f"{vol:.2f}")
    if "muted" in data:
        muted = bool(data["muted"])
        svc["audio"].set_muted(muted)
        svc["db"].set_setting("audio_muted", "1" if muted else "0")
    return jsonify(svc["audio"].status())


@api_bp.post("/audio/test")
def audio_test():
    svc = _services()
    data = request.get_json(silent=True) or {}
    event = str(data.get("event", "start")).strip().lower()
    try:
        res = svc["audio"].play(event)
        return jsonify({"result": res, "audio": svc["audio"].status()})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


# ----------------------------------------------------------------------
# PLAYERS
# ----------------------------------------------------------------------
@api_bp.get("/players")
def list_players():
    svc = _services()
    search = request.args.get("search", "")
    scope = request.args.get("scope", "all")
    return jsonify({"players": svc["analytics"].list_players(search=search, scope=scope)})


@api_bp.post("/players")
def create_player():
    svc = _services()
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", ""))
    email_or_tag = str(data.get("email_or_tag", ""))
    notes = str(data.get("notes", ""))
    try:
        player = svc["analytics"].create_player(name=name, email_or_tag=email_or_tag, notes=notes)
        return jsonify({"player": player}), 201
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@api_bp.get("/players/<int:player_id>")
def get_player(player_id: int):
    svc = _services()
    scope = request.args.get("scope", "all")
    try:
        return jsonify(svc["analytics"].get_player_profile(player_id, scope=scope))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 404


@api_bp.get("/players/compare")
def compare_players():
    svc = _services()
    raw_ids = request.args.get("ids", "")
    scope = request.args.get("scope", "all")
    try:
        ids = [int(x) for x in raw_ids.split(",") if x.strip()]
    except ValueError:
        return jsonify({"error": "Invalid player IDs list"}), 400
    return jsonify({"comparison": svc["analytics"].compare_players(ids, scope=scope)})


# ----------------------------------------------------------------------
# LIVE GAME & SIMULATION
# ----------------------------------------------------------------------
@api_bp.get("/game/live")
def get_live_game():
    svc = _services()
    return jsonify({
        "live": svc["engine"].get_live_state(),
        "arduino": svc["serial"].status(),
        "audio": svc["audio"].status(),
    })


@api_bp.post("/game/start")
def start_game():
    svc = _services()
    data = request.get_json(silent=True) or {}
    if "player_id" not in data:
        return jsonify({"error": "player_id is required"}), 400
    try:
        player_id = int(data["player_id"])
        difficulty = str(data.get("difficulty", "Medium"))
        zone_count = int(data["zone_count"]) if data.get("zone_count") is not None else None
        timer_mode = str(data.get("timer_mode", "ELAPSED"))
        is_sim = data.get("is_simulated")
        state = svc["engine"].start_game(
            player_id=player_id,
            difficulty=difficulty,
            zone_count=zone_count,
            timer_mode=timer_mode,
            is_simulated=is_sim,
        )
        return jsonify({"live": state}), 201
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400


@api_bp.post("/game/pause")
def pause_game():
    try:
        return jsonify({"live": _services()["engine"].pause_game()})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@api_bp.post("/game/resume")
def resume_game():
    try:
        return jsonify({"live": _services()["engine"].resume_game()})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@api_bp.post("/game/reset")
def reset_game():
    return jsonify({"live": _services()["engine"].reset_game()})


@api_bp.post("/game/finish")
def finish_game():
    data = request.get_json(silent=True) or {}
    result = str(data.get("result", "WIN")).upper()
    try:
        return jsonify({"live": _services()["engine"].finish_game(result=result)})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@api_bp.post("/simulation/mode")
def set_simulation_mode():
    data = request.get_json(silent=True) or {}
    enabled = bool(data.get("enabled", False))
    state = _services()["engine"].set_simulation_mode(enabled)
    return jsonify({"simulation_mode": state, "live": _services()["engine"].get_live_state()})


@api_bp.post("/simulation/zone/<int:zone_number>")
def simulate_zone_hit(zone_number: int):
    try:
        res = _services()["engine"].record_mistake(zone_number, source="SIMULATION")
        return jsonify(res)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@api_bp.post("/simulation/finish")
def simulate_finish():
    try:
        return jsonify({"live": _services()["engine"].finish_game(result="WIN")})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@api_bp.post("/simulation/clear")
def clear_simulated():
    deleted = _services()["analytics"].clear_simulated_data()
    return jsonify({"deleted_games": deleted})


# ----------------------------------------------------------------------
# OVERVIEW, ANALYTICS, LEADERBOARD, HISTORY, RESULTS & REPORTS
# ----------------------------------------------------------------------
@api_bp.get("/overview")
def api_overview():
    scope = request.args.get("scope", "all")
    return jsonify(_services()["analytics"].get_overview(scope=scope))


@api_bp.get("/analytics")
def api_analytics():
    scope = request.args.get("scope", "all")
    return jsonify(_services()["analytics"].get_analytics(scope=scope))


@api_bp.get("/leaderboard")
def api_leaderboard():
    difficulty = request.args.get("difficulty", "All")
    sort_by = request.args.get("sort_by", "overall")
    scope = request.args.get("scope", "all")
    return jsonify({
        "leaderboard": _services()["analytics"].get_leaderboard(
            difficulty=difficulty, sort_by=sort_by, scope=scope
        )
    })


@api_bp.get("/history")
def api_history():
    difficulty = request.args.get("difficulty", "All")
    result = request.args.get("result", "All")
    scope = request.args.get("scope", "all")
    search = request.args.get("search", "")
    limit = int(request.args.get("limit", 100))
    return jsonify({
        "history": _services()["analytics"].get_history(
            difficulty=difficulty, result=result, scope=scope, search=search, limit=limit
        )
    })


@api_bp.get("/results/latest")
def api_latest_result():
    res = _services()["analytics"].get_game_result(None)
    if not res:
        return jsonify({"result": None})
    return jsonify({"result": res})


@api_bp.get("/results/<int:game_id>")
def api_game_result(game_id: int):
    res = _services()["analytics"].get_game_result(game_id)
    if not res:
        return jsonify({"error": "Game not found"}), 404
    return jsonify({"result": res})


@api_bp.get("/export/csv")
def export_csv():
    svc = _services()
    player_id_raw = request.args.get("player_id")
    player_id = int(player_id_raw) if player_id_raw and player_id_raw.isdigit() else None
    difficulty = request.args.get("difficulty", "All")
    scope = request.args.get("scope", "all")
    csv_text = svc["analytics"].export_games_csv(
        player_id=player_id, difficulty=difficulty, scope=scope
    )
    filename = f"buzz_wire_report_{'player_' + str(player_id) if player_id else 'all'}.csv"
    return Response(
        csv_text,
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@api_bp.get("/export/json")
def export_json():
    svc = _services()
    scope = request.args.get("scope", "all")
    history = svc["analytics"].get_history(scope=scope, limit=500)
    return Response(
        jsonify({"games": history}).get_data(as_text=True),
        mimetype="application/json",
        headers={"Content-Disposition": "attachment; filename=buzz_wire_results.json"},
    )
