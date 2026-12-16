"""
Self-contained SAMPLE / DEMO dataset and analytics engine for the Public Demo Dashboard.
Completely isolated from the local live SQLite database, laptop files, and Arduino serial ports.
"""

from __future__ import annotations

import csv
import io
from typing import Any

ZONES = [
    {"zone_number": 1, "zone_name": "Zone 1 – Easy Curve", "difficulty_label": "Easy", "color_hex": "#10B981"},
    {"zone_number": 2, "zone_name": "Zone 2 – Sharp Corner", "difficulty_label": "Medium", "color_hex": "#F59E0B"},
    {"zone_number": 3, "zone_name": "Zone 3 – Narrow Zig-Zag", "difficulty_label": "Hard", "color_hex": "#F97316"},
    {"zone_number": 4, "zone_name": "Zone 4 – Final Challenge", "difficulty_label": "Expert", "color_hex": "#EF4444"},
]

SAMPLE_PLAYERS = [
    {"id": 1, "player_code": "DEMO-001", "name": "Demo Player 01 (Maya)", "email_or_tag": "Sample Cohort A", "created_at": "2026-12-10 09:30:00"},
    {"id": 2, "player_code": "DEMO-002", "name": "Demo Player 02 (Arjun)", "email_or_tag": "Sample Cohort A", "created_at": "2026-12-10 10:05:00"},
    {"id": 3, "player_code": "DEMO-003", "name": "Demo Player 03 (Neha)", "email_or_tag": "Sample Cohort B", "created_at": "2026-12-11 11:15:00"},
    {"id": 4, "player_code": "DEMO-004", "name": "Demo Player 04 (Vikram)", "email_or_tag": "Sample Cohort B", "created_at": "2026-12-11 14:20:00"},
    {"id": 5, "player_code": "DEMO-005", "name": "Demo Player 05 (Sana)", "email_or_tag": "Sample Cohort C", "created_at": "2026-12-12 10:40:00"},
    {"id": 6, "player_code": "DEMO-006", "name": "Demo Player 06 (Kabir)", "email_or_tag": "Sample Cohort C", "created_at": "2026-12-12 15:10:00"},
]

# Deterministic, realistic simulated game sessions: (id, player_id, difficulty, duration_s, mistake_zones, result, start_time)
_RAW_SESSIONS = [
    (1, 1, "Easy",   18.4, [],           "WIN",     "2026-12-10 10:15:00"),
    (2, 2, "Easy",   22.1, [2],          "WIN",     "2026-12-10 10:35:00"),
    (3, 3, "Easy",   25.8, [1, 3],       "WIN",     "2026-12-11 11:30:00"),
    (4, 1, "Medium", 24.6, [3],          "WIN",     "2026-12-11 12:10:00"),
    (5, 4, "Medium", 31.2, [2, 3, 4],    "WIN",     "2026-12-11 14:45:00"),
    (6, 2, "Medium", 27.9, [3, 4],       "WIN",     "2026-12-12 11:05:00"),
    (7, 5, "Easy",   19.7, [3],          "WIN",     "2026-12-12 11:45:00"),
    (8, 6, "Medium", 35.4, [1, 2, 3, 4], "WIN",     "2026-12-12 15:30:00"),
    (9, 1, "Hard",   29.5, [3, 4],       "WIN",     "2026-12-13 10:15:00"),
    (10, 5, "Hard",  33.8, [2, 3, 4],    "WIN",     "2026-12-13 11:00:00"),
    (11, 3, "Hard",  42.0, [2, 3, 3, 4], "WIN",     "2026-12-13 12:20:00"),
    (12, 4, "Hard",  60.0, [1, 3, 4, 4], "TIMEOUT", "2026-12-13 14:10:00"),
    (13, 6, "Easy",  21.3, [2],          "WIN",     "2026-12-14 09:50:00"),
    (14, 2, "Hard",  36.2, [3, 3, 4],    "WIN",     "2026-12-14 11:30:00"),
    (15, 5, "Medium",22.4, [],           "WIN",     "2026-12-15 10:25:00"),
]


def _accuracy(zone_count: int, mistakes: int, result: str) -> float:
    if result == "ABORTED":
        return 0.0
    return round(100.0 * zone_count / max(1, zone_count + mistakes), 1)


def _build_datasets() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    player_map = {p["id"]: p for p in SAMPLE_PLAYERS}
    zone_map = {z["zone_number"]: z["zone_name"] for z in ZONES}
    games: list[dict[str, Any]] = []
    mistakes: list[dict[str, Any]] = []

    for gid, pid, diff, dur, hit_zones, result, ts in _RAW_SESSIONS:
        p = player_map[pid]
        m_count = len(hit_zones)
        acc = _accuracy(4, m_count, result)
        games.append({
            "id": gid,
            "game_uuid": f"DEMO-{gid:04d}",
            "player_id": pid,
            "player_code": p["player_code"],
            "player_name": p["name"],
            "difficulty": diff,
            "zone_count": 4,
            "timer_mode": "COUNTDOWN" if result == "TIMEOUT" else "ELAPSED",
            "status": "FINISHED",
            "start_time": ts,
            "finish_time": ts,
            "duration_seconds": dur,
            "mistake_count": m_count,
            "accuracy_percent": acc,
            "result": result,
            "source": "SIMULATION",
            "is_simulated": 1,
            "is_demo": True,
        })
        for idx, znum in enumerate(hit_zones, start=1):
            offset = round(dur * (idx / (m_count + 1)), 2)
            mistakes.append({
                "id": len(mistakes) + 1,
                "game_id": gid,
                "zone_number": znum,
                "zone_name": zone_map[znum],
                "elapsed_seconds": offset,
                "recorded_at": ts,
            })

    return games, mistakes


SAMPLE_GAMES, SAMPLE_MISTAKES = _build_datasets()


def list_players(search: str = "") -> list[dict[str, Any]]:
    q = search.strip().lower()
    out = []
    for p in SAMPLE_PLAYERS:
        if q and q not in p["name"].lower() and q not in p["player_code"].lower() and q not in p["email_or_tag"].lower():
            continue
        pgames = [g for g in SAMPLE_GAMES if g["player_id"] == p["id"]]
        wins = [g for g in pgames if g["result"] == "WIN"]
        out.append({
            **p,
            "total_games": len(pgames),
            "wins": len(wins),
            "avg_time": round(sum(g["duration_seconds"] for g in wins) / len(wins), 2) if wins else None,
            "best_time": min((g["duration_seconds"] for g in wins), default=None),
            "total_mistakes": sum(g["mistake_count"] for g in pgames),
            "avg_mistakes": round(sum(g["mistake_count"] for g in pgames) / len(pgames), 2) if pgames else None,
            "avg_accuracy": round(sum(g["accuracy_percent"] for g in pgames) / len(pgames), 1) if pgames else None,
        })
    return out


def get_player_profile(player_id: int) -> dict[str, Any] | None:
    players = [p for p in list_players() if p["id"] == player_id]
    if not players:
        return None
    p = players[0]
    sessions = [g for g in reversed(SAMPLE_GAMES) if g["player_id"] == player_id]
    g_ids = {g["id"] for g in sessions}
    zone_counts = {z["zone_number"]: 0 for z in ZONES}
    for m in SAMPLE_MISTAKES:
        if m["game_id"] in g_ids:
            zone_counts[m["zone_number"]] += 1
    zone_breakdown = [{**z, "mistake_count": zone_counts[z["zone_number"]]} for z in ZONES]
    return {
        "player": p,
        "stats": {
            "total_games": p["total_games"],
            "wins": p["wins"],
            "avg_time": p["avg_time"],
            "best_time": p["best_time"],
            "avg_mistakes": p["avg_mistakes"],
            "avg_accuracy": p["avg_accuracy"],
        },
        "sessions": sessions,
        "zone_breakdown": zone_breakdown,
    }


def compare_players(player_ids: list[int]) -> list[dict[str, Any]]:
    return [p for p in list_players() if p["id"] in player_ids]


def get_overview() -> dict[str, Any]:
    wins = [g for g in SAMPLE_GAMES if g["result"] == "WIN"]
    lb = get_leaderboard()
    best = lb[0] if lb else None
    return {
        "is_demo": True,
        "total_players": len(SAMPLE_PLAYERS),
        "total_sessions": len(SAMPLE_GAMES),
        "total_completed": len(wins),
        "avg_completion_time": round(sum(g["duration_seconds"] for g in wins) / len(wins), 2),
        "total_mistakes": sum(g["mistake_count"] for g in SAMPLE_GAMES),
        "avg_accuracy": round(sum(g["accuracy_percent"] for g in SAMPLE_GAMES) / len(SAMPLE_GAMES), 1),
        "best_player": {
            "id": best["player_id"],
            "player_code": best["player_code"],
            "name": best["player_name"],
            "best_time": best["best_time"],
            "avg_accuracy": best["avg_accuracy"],
        } if best else None,
        "recent_sessions": list(reversed(SAMPLE_GAMES))[:8],
    }


def get_analytics() -> dict[str, Any]:
    zone_counts = {z["zone_number"]: 0 for z in ZONES}
    for m in SAMPLE_MISTAKES:
        zone_counts[m["zone_number"]] += 1
    mistakes_by_zone = [{**z, "mistake_count": zone_counts[z["zone_number"]]} for z in ZONES]
    hardest = max(mistakes_by_zone, key=lambda z: z["mistake_count"])

    wins = [g for g in SAMPLE_GAMES if g["result"] == "WIN"]
    time_comp = wins[-12:]

    player_perf = list_players()
    diff_comp = []
    for d in ("Easy", "Medium", "Hard"):
        dg = [g for g in SAMPLE_GAMES if g["difficulty"] == d]
        dw = [g for g in dg if g["result"] == "WIN"]
        diff_comp.append({
            "difficulty": d,
            "total_games": len(dg),
            "wins": len(dw),
            "avg_time": round(sum(g["duration_seconds"] for g in dw) / len(dw), 2) if dw else 0.0,
            "avg_mistakes": round(sum(g["mistake_count"] for g in dg) / len(dg), 2) if dg else 0.0,
            "avg_accuracy": round(sum(g["accuracy_percent"] for g in dg) / len(dg), 1) if dg else 0.0,
        })

    return {
        "is_demo": True,
        "mistakes_by_zone": mistakes_by_zone,
        "most_challenging_zone": hardest,
        "avg_mistakes_per_player": round(sum(g["mistake_count"] for g in SAMPLE_GAMES) / len(SAMPLE_PLAYERS), 2),
        "completion_time_comparison": time_comp,
        "player_performance": player_perf,
        "difficulty_comparison": diff_comp,
        "accuracy_trends": SAMPLE_GAMES,
    }


def get_leaderboard(difficulty: str = "All", sort_by: str = "overall") -> list[dict[str, Any]]:
    wins = [g for g in SAMPLE_GAMES if g["result"] == "WIN" and (difficulty == "All" or g["difficulty"] == difficulty)]
    by_player: dict[int, list[dict[str, Any]]] = {}
    for g in wins:
        by_player.setdefault(g["player_id"], []).append(g)

    entries = []
    for pid, pgames in by_player.items():
        avg_acc = round(sum(g["accuracy_percent"] for g in pgames) / len(pgames), 1)
        best_t = round(min(g["duration_seconds"] for g in pgames), 2)
        speed_score = max(0.0, 100.0 - best_t * 0.6)
        entries.append({
            "player_id": pid,
            "player_code": pgames[0]["player_code"],
            "player_name": pgames[0]["player_name"],
            "wins": len(pgames),
            "best_time": best_t,
            "avg_time": round(sum(g["duration_seconds"] for g in pgames) / len(pgames), 2),
            "fewest_mistakes": min(g["mistake_count"] for g in pgames),
            "avg_mistakes": round(sum(g["mistake_count"] for g in pgames) / len(pgames), 2),
            "avg_accuracy": avg_acc,
            "overall_score": round(avg_acc * 0.65 + speed_score * 0.35, 1),
        })

    if sort_by == "fastest":
        entries.sort(key=lambda x: (x["best_time"], x["fewest_mistakes"], -x["avg_accuracy"]))
    elif sort_by == "fewest_mistakes":
        entries.sort(key=lambda x: (x["fewest_mistakes"], x["best_time"], -x["avg_accuracy"]))
    else:
        entries.sort(key=lambda x: (-x["overall_score"], x["fewest_mistakes"], x["best_time"]))

    for idx, e in enumerate(entries, start=1):
        e["rank"] = idx
    return entries


def get_history(difficulty: str = "All", result: str = "All", search: str = "") -> list[dict[str, Any]]:
    q = search.strip().lower()
    rows = []
    for g in reversed(SAMPLE_GAMES):
        if difficulty in ("Easy", "Medium", "Hard") and g["difficulty"] != difficulty:
            continue
        if result in ("WIN", "TIMEOUT", "ABORTED") and g["result"] != result:
            continue
        if q and q not in g["player_name"].lower() and q not in g["player_code"].lower() and q not in g["game_uuid"].lower():
            continue
        rows.append(g)
    return rows


def get_game_result(game_id: int | None = None) -> dict[str, Any] | None:
    target = SAMPLE_GAMES[-1] if game_id is None else next((g for g in SAMPLE_GAMES if g["id"] == game_id), None)
    if not target:
        return None
    events = [m for m in SAMPLE_MISTAKES if m["game_id"] == target["id"]]
    counts = {z["zone_number"]: 0 for z in ZONES}
    for e in events:
        counts[e["zone_number"]] += 1
    zone_summary = [{**z, "mistakes": counts[z["zone_number"]]} for z in ZONES]
    return {"game": target, "mistakes": events, "zone_summary": zone_summary}


def export_csv(player_id: int | None = None) -> str:
    rows = [g for g in reversed(SAMPLE_GAMES) if (player_id is None or g["player_id"] == player_id)]
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow([
        "Demo Game ID", "Player ID", "Player Name", "Difficulty",
        "Duration (s)", "Mistakes", "Accuracy (%)", "Result", "Dataset",
    ])
    for g in rows:
        w.writerow([
            g["game_uuid"], g["player_code"], g["player_name"], g["difficulty"],
            g["duration_seconds"], g["mistake_count"], g["accuracy_percent"], g["result"], "SAMPLE / DEMO",
        ])
    return buf.getvalue()
