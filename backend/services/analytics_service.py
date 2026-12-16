"""
Database-driven Analytics, Player Management, Leaderboard, History, and CSV Reporting Service.
Never returns hardcoded statistics — every figure is computed directly from SQLite records.
"""

from __future__ import annotations

import csv
import io
from typing import Any

from backend.database.db import DatabaseManager, local_now_display


class AnalyticsService:
    """Queries and aggregates real Buzz Wire performance data from SQLite."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    @staticmethod
    def _scope_clause(scope: str, alias: str = "g") -> tuple[str, list[Any]]:
        if scope == "hardware":
            return f" AND {alias}.is_simulated = 0 ", []
        if scope == "simulation":
            return f" AND {alias}.is_simulated = 1 ", []
        return "", []

    # ------------------------------------------------------------------
    # PLAYER MANAGEMENT
    # ------------------------------------------------------------------
    def create_player(self, name: str, email_or_tag: str = "", notes: str = "") -> dict[str, Any]:
        clean_name = " ".join(name.strip().split())
        if len(clean_name) < 2 or len(clean_name) > 60:
            raise ValueError("Player name must be between 2 and 60 characters.")
        clean_tag = email_or_tag.strip()[:80]
        clean_notes = notes.strip()[:200]

        with self.db.connection() as conn:
            code = self.db.generate_next_player_code(conn)
            ts = local_now_display()
            cur = conn.execute(
                """
                INSERT INTO players (player_code, name, email_or_tag, notes, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (code, clean_name, clean_tag, clean_notes, ts),
            )
            pid = int(cur.lastrowid)
        return self.get_player_profile(pid)["player"]

    def list_players(self, search: str = "", scope: str = "all") -> list[dict[str, Any]]:
        scope_sql, scope_params = self._scope_clause(scope, "g")
        q = f"%{search.strip()}%"
        with self.db.connection() as conn:
            rows = conn.execute(
                f"""
                SELECT
                    p.id, p.player_code, p.name, p.email_or_tag, p.notes, p.created_at,
                    COUNT(g.id) AS total_games,
                    SUM(CASE WHEN g.result = 'WIN' THEN 1 ELSE 0 END) AS wins,
                    ROUND(AVG(CASE WHEN g.result = 'WIN' THEN g.duration_seconds END), 2) AS avg_time,
                    MIN(CASE WHEN g.result = 'WIN' THEN g.duration_seconds END) AS best_time,
                    COALESCE(SUM(g.mistake_count), 0) AS total_mistakes,
                    ROUND(AVG(CASE WHEN g.status = 'FINISHED' THEN g.mistake_count END), 2) AS avg_mistakes,
                    ROUND(AVG(CASE WHEN g.status = 'FINISHED' THEN g.accuracy_percent END), 1) AS avg_accuracy
                FROM players p
                LEFT JOIN games g ON g.player_id = p.id {scope_sql}
                WHERE (p.name LIKE ? OR p.player_code LIKE ? OR p.email_or_tag LIKE ?)
                GROUP BY p.id
                ORDER BY p.id DESC
                """,
                (*scope_params, q, q, q),
            ).fetchall()
            return [dict(r) for r in rows]

    def get_player_profile(self, player_id: int, scope: str = "all") -> dict[str, Any]:
        scope_sql, scope_params = self._scope_clause(scope, "g")
        with self.db.connection() as conn:
            player = conn.execute(
                "SELECT id, player_code, name, email_or_tag, notes, created_at FROM players WHERE id = ?",
                (player_id,),
            ).fetchone()
            if not player:
                raise ValueError(f"Player ID {player_id} not found.")

            stats_row = conn.execute(
                f"""
                SELECT
                    COUNT(g.id) AS total_games,
                    SUM(CASE WHEN g.result = 'WIN' THEN 1 ELSE 0 END) AS wins,
                    ROUND(AVG(CASE WHEN g.result = 'WIN' THEN g.duration_seconds END), 2) AS avg_time,
                    MIN(CASE WHEN g.result = 'WIN' THEN g.duration_seconds END) AS best_time,
                    COALESCE(SUM(g.mistake_count), 0) AS total_mistakes,
                    ROUND(AVG(CASE WHEN g.status = 'FINISHED' THEN g.mistake_count END), 2) AS avg_mistakes,
                    ROUND(AVG(CASE WHEN g.status = 'FINISHED' THEN g.accuracy_percent END), 1) AS avg_accuracy
                FROM games g
                WHERE g.player_id = ? {scope_sql}
                """,
                (player_id, *scope_params),
            ).fetchone()

            sessions = conn.execute(
                f"""
                SELECT g.*
                FROM games g
                WHERE g.player_id = ? {scope_sql}
                ORDER BY g.id DESC
                LIMIT 50
                """,
                (player_id, *scope_params),
            ).fetchall()

            zone_hits = conn.execute(
                f"""
                SELECT z.zone_number, z.zone_name, z.color_hex, COUNT(m.id) AS mistake_count
                FROM zones z
                LEFT JOIN mistake_events m ON m.zone_number = z.zone_number
                LEFT JOIN games g ON g.id = m.game_id AND g.player_id = ? {scope_sql}
                GROUP BY z.zone_number
                ORDER BY z.zone_number ASC
                """,
                (player_id, *scope_params),
            ).fetchall()

            return {
                "player": dict(player),
                "stats": dict(stats_row) if stats_row else {},
                "sessions": [dict(s) for s in sessions],
                "zone_breakdown": [dict(z) for z in zone_hits],
            }

    def compare_players(self, player_ids: list[int], scope: str = "all") -> list[dict[str, Any]]:
        if not player_ids:
            return []
        scope_sql, scope_params = self._scope_clause(scope, "g")
        placeholders = ",".join("?" for _ in player_ids)
        with self.db.connection() as conn:
            rows = conn.execute(
                f"""
                SELECT
                    p.id, p.player_code, p.name,
                    COUNT(g.id) AS total_games,
                    SUM(CASE WHEN g.result = 'WIN' THEN 1 ELSE 0 END) AS wins,
                    ROUND(AVG(CASE WHEN g.result = 'WIN' THEN g.duration_seconds END), 2) AS avg_time,
                    MIN(CASE WHEN g.result = 'WIN' THEN g.duration_seconds END) AS best_time,
                    ROUND(AVG(CASE WHEN g.status = 'FINISHED' THEN g.mistake_count END), 2) AS avg_mistakes,
                    ROUND(AVG(CASE WHEN g.status = 'FINISHED' THEN g.accuracy_percent END), 1) AS avg_accuracy
                FROM players p
                LEFT JOIN games g ON g.player_id = p.id {scope_sql}
                WHERE p.id IN ({placeholders})
                GROUP BY p.id
                """,
                (*scope_params, *player_ids),
            ).fetchall()
            return [dict(r) for r in rows]

    # ------------------------------------------------------------------
    # OVERVIEW KPIs
    # ------------------------------------------------------------------
    def get_overview(self, scope: str = "all") -> dict[str, Any]:
        scope_sql, scope_params = self._scope_clause(scope, "g")
        with self.db.connection() as conn:
            total_players = conn.execute("SELECT COUNT(*) AS c FROM players").fetchone()["c"]
            agg = conn.execute(
                f"""
                SELECT
                    COUNT(g.id) AS total_sessions,
                    SUM(CASE WHEN g.result = 'WIN' THEN 1 ELSE 0 END) AS total_completed,
                    ROUND(AVG(CASE WHEN g.result = 'WIN' THEN g.duration_seconds END), 2) AS avg_completion_time,
                    COALESCE(SUM(g.mistake_count), 0) AS total_mistakes,
                    ROUND(AVG(CASE WHEN g.status = 'FINISHED' THEN g.accuracy_percent END), 1) AS avg_accuracy,
                    ROUND(AVG(CASE WHEN g.status = 'FINISHED' THEN g.mistake_count END), 2) AS avg_mistakes_per_game
                FROM games g
                WHERE 1=1 {scope_sql}
                """,
                scope_params,
            ).fetchone()

            best_row = conn.execute(
                f"""
                SELECT
                    p.id, p.player_code, p.name,
                    MIN(g.duration_seconds) AS best_time,
                    MIN(g.mistake_count) AS min_mistakes,
                    ROUND(AVG(g.accuracy_percent), 1) AS avg_accuracy,
                    COUNT(g.id) AS wins
                FROM games g
                JOIN players p ON p.id = g.player_id
                WHERE g.result = 'WIN' {scope_sql}
                GROUP BY p.id
                ORDER BY avg_accuracy DESC, best_time ASC
                LIMIT 1
                """,
                scope_params,
            ).fetchone()

            recent = conn.execute(
                f"""
                SELECT g.*, p.name AS player_name, p.player_code
                FROM games g
                JOIN players p ON p.id = g.player_id
                WHERE 1=1 {scope_sql}
                ORDER BY g.id DESC
                LIMIT 8
                """,
                scope_params,
            ).fetchall()

            return {
                "scope": scope,
                "total_players": int(total_players),
                "total_sessions": int(agg["total_sessions"] or 0),
                "total_completed": int(agg["total_completed"] or 0),
                "avg_completion_time": agg["avg_completion_time"],
                "total_mistakes": int(agg["total_mistakes"] or 0),
                "avg_accuracy": agg["avg_accuracy"],
                "avg_mistakes_per_game": agg["avg_mistakes_per_game"],
                "best_player": dict(best_row) if best_row else None,
                "recent_sessions": [dict(r) for r in recent],
            }

    # ------------------------------------------------------------------
    # DETAILED ANALYTICS
    # ------------------------------------------------------------------
    def get_analytics(self, scope: str = "all") -> dict[str, Any]:
        scope_sql, scope_params = self._scope_clause(scope, "g")
        with self.db.connection() as conn:
            zone_counts = {
                r["zone_number"]: {
                    "zone_number": r["zone_number"],
                    "zone_name": r["zone_name"],
                    "difficulty_label": r["difficulty_label"],
                    "color_hex": r["color_hex"],
                    "mistake_count": 0,
                }
                for r in conn.execute("SELECT * FROM zones ORDER BY zone_number ASC").fetchall()
            }
            hits = conn.execute(
                f"""
                SELECT m.zone_number, COUNT(m.id) AS cnt
                FROM mistake_events m
                JOIN games g ON g.id = m.game_id
                WHERE 1=1 {scope_sql}
                GROUP BY m.zone_number
                """,
                scope_params,
            ).fetchall()
            for h in hits:
                if h["zone_number"] in zone_counts:
                    zone_counts[h["zone_number"]]["mistake_count"] = int(h["cnt"])
            mistakes_by_zone = list(zone_counts.values())

            hardest = max(mistakes_by_zone, key=lambda z: z["mistake_count"], default=None)
            if hardest and hardest["mistake_count"] == 0:
                hardest = None

            time_comp = conn.execute(
                f"""
                SELECT g.id, g.game_uuid, p.name AS player_name, p.player_code,
                       g.difficulty, g.duration_seconds, g.mistake_count, g.accuracy_percent, g.start_time
                FROM games g
                JOIN players p ON p.id = g.player_id
                WHERE g.result = 'WIN' {scope_sql}
                ORDER BY g.id DESC
                LIMIT 12
                """,
                scope_params,
            ).fetchall()

            player_perf = conn.execute(
                f"""
                SELECT
                    p.id, p.player_code, p.name,
                    COUNT(g.id) AS total_games,
                    SUM(CASE WHEN g.result = 'WIN' THEN 1 ELSE 0 END) AS wins,
                    ROUND(AVG(CASE WHEN g.result = 'WIN' THEN g.duration_seconds END), 2) AS avg_time,
                    ROUND(AVG(CASE WHEN g.status = 'FINISHED' THEN g.mistake_count END), 2) AS avg_mistakes,
                    ROUND(AVG(CASE WHEN g.status = 'FINISHED' THEN g.accuracy_percent END), 1) AS avg_accuracy
                FROM players p
                JOIN games g ON g.player_id = p.id
                WHERE g.status = 'FINISHED' {scope_sql}
                GROUP BY p.id
                ORDER BY avg_accuracy DESC, avg_time ASC
                LIMIT 12
                """,
                scope_params,
            ).fetchall()

            diff_rows = conn.execute(
                f"""
                SELECT
                    g.difficulty,
                    COUNT(g.id) AS total_games,
                    SUM(CASE WHEN g.result = 'WIN' THEN 1 ELSE 0 END) AS wins,
                    ROUND(AVG(CASE WHEN g.result = 'WIN' THEN g.duration_seconds END), 2) AS avg_time,
                    ROUND(AVG(CASE WHEN g.status = 'FINISHED' THEN g.mistake_count END), 2) AS avg_mistakes,
                    ROUND(AVG(CASE WHEN g.status = 'FINISHED' THEN g.accuracy_percent END), 1) AS avg_accuracy
                FROM games g
                WHERE g.status IN ('FINISHED', 'ABORTED') {scope_sql}
                GROUP BY g.difficulty
                """,
                scope_params,
            ).fetchall()

            trends = conn.execute(
                f"""
                SELECT g.id, g.start_time, p.name AS player_name, g.difficulty,
                       g.accuracy_percent, g.duration_seconds, g.mistake_count
                FROM games g
                JOIN players p ON p.id = g.player_id
                WHERE g.status = 'FINISHED' {scope_sql}
                ORDER BY g.id ASC
                LIMIT 25
                """,
                scope_params,
            ).fetchall()

            avg_mistakes_player_row = conn.execute(
                f"""
                SELECT ROUND(AVG(pm.tot), 2) AS avg_per_player
                FROM (
                    SELECT g.player_id, SUM(g.mistake_count) AS tot
                    FROM games g
                    WHERE g.status IN ('FINISHED', 'ABORTED') {scope_sql}
                    GROUP BY g.player_id
                ) pm
                """,
                scope_params,
            ).fetchone()

            return {
                "scope": scope,
                "mistakes_by_zone": mistakes_by_zone,
                "most_challenging_zone": hardest,
                "completion_time_comparison": list(reversed([dict(r) for r in time_comp])),
                "player_performance": [dict(r) for r in player_perf],
                "difficulty_comparison": [dict(r) for r in diff_rows],
                "accuracy_trends": [dict(r) for r in trends],
                "avg_mistakes_per_player": avg_mistakes_player_row["avg_per_player"] if avg_mistakes_player_row else None,
            }

    # ------------------------------------------------------------------
    # LEADERBOARD & HISTORY & SINGLE RESULT
    # ------------------------------------------------------------------
    def get_leaderboard(
        self,
        difficulty: str = "All",
        sort_by: str = "overall",
        scope: str = "all",
    ) -> list[dict[str, Any]]:
        scope_sql, scope_params = self._scope_clause(scope, "g")
        diff_sql = " AND g.difficulty = ? " if difficulty in ("Easy", "Medium", "Hard") else ""
        diff_params = [difficulty] if diff_sql else []

        with self.db.connection() as conn:
            rows = conn.execute(
                f"""
                SELECT
                    p.id AS player_id,
                    p.player_code,
                    p.name AS player_name,
                    COUNT(g.id) AS wins,
                    ROUND(MIN(g.duration_seconds), 2) AS best_time,
                    ROUND(AVG(g.duration_seconds), 2) AS avg_time,
                    MIN(g.mistake_count) AS fewest_mistakes,
                    ROUND(AVG(g.mistake_count), 2) AS avg_mistakes,
                    ROUND(MAX(g.accuracy_percent), 1) AS best_accuracy,
                    ROUND(AVG(g.accuracy_percent), 1) AS avg_accuracy
                FROM games g
                JOIN players p ON p.id = g.player_id
                WHERE g.result = 'WIN' {scope_sql} {diff_sql}
                GROUP BY p.id
                """,
                (*scope_params, *diff_params),
            ).fetchall()

        entries = []
        for r in rows:
            d = dict(r)
            avg_acc = float(d["avg_accuracy"] or 0.0)
            best_t = float(d["best_time"] or 0.0)
            speed_score = max(0.0, 100.0 - best_t * 0.6)
            d["overall_score"] = round(avg_acc * 0.65 + speed_score * 0.35, 1)
            entries.append(d)

        if sort_by == "fastest":
            entries.sort(key=lambda x: (x["best_time"], x["fewest_mistakes"], -x["avg_accuracy"]))
        elif sort_by == "fewest_mistakes":
            entries.sort(key=lambda x: (x["fewest_mistakes"], x["best_time"], -x["avg_accuracy"]))
        else:
            entries.sort(key=lambda x: (-x["overall_score"], x["fewest_mistakes"], x["best_time"]))

        for idx, e in enumerate(entries, start=1):
            e["rank"] = idx
        return entries

    def get_history(
        self,
        difficulty: str = "All",
        result: str = "All",
        scope: str = "all",
        search: str = "",
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        scope_sql, scope_params = self._scope_clause(scope, "g")
        clauses = []
        params: list[Any] = list(scope_params)
        if difficulty in ("Easy", "Medium", "Hard"):
            clauses.append("AND g.difficulty = ?")
            params.append(difficulty)
        if result in ("WIN", "TIMEOUT", "ABORTED", "IN_PROGRESS"):
            clauses.append("AND g.result = ?")
            params.append(result)
        if search.strip():
            clauses.append("AND (p.name LIKE ? OR p.player_code LIKE ? OR g.game_uuid LIKE ?)")
            q = f"%{search.strip()}%"
            params.extend([q, q, q])

        extra_sql = " ".join(clauses)
        params.append(min(500, max(1, int(limit))))

        with self.db.connection() as conn:
            rows = conn.execute(
                f"""
                SELECT g.*, p.name AS player_name, p.player_code
                FROM games g
                JOIN players p ON p.id = g.player_id
                WHERE 1=1 {scope_sql} {extra_sql}
                ORDER BY g.id DESC
                LIMIT ?
                """,
                params,
            ).fetchall()
            return [dict(r) for r in rows]

    def get_game_result(self, game_id: int | None = None) -> dict[str, Any] | None:
        with self.db.connection() as conn:
            if game_id is None:
                row = conn.execute(
                    """
                    SELECT g.*, p.name AS player_name, p.player_code
                    FROM games g
                    JOIN players p ON p.id = g.player_id
                    ORDER BY g.id DESC
                    LIMIT 1
                    """
                ).fetchone()
            else:
                row = conn.execute(
                    """
                    SELECT g.*, p.name AS player_name, p.player_code
                    FROM games g
                    JOIN players p ON p.id = g.player_id
                    WHERE g.id = ?
                    """,
                    (game_id,),
                ).fetchone()

            if not row:
                return None

            game = dict(row)
            events = conn.execute(
                """
                SELECT zone_number, zone_name, elapsed_seconds, recorded_at
                FROM mistake_events
                WHERE game_id = ?
                ORDER BY id ASC
                """,
                (game["id"],),
            ).fetchall()

            zones = self.db.get_zones(game["zone_count"])
            counts = {z["zone_number"]: 0 for z in zones}
            for ev in events:
                if ev["zone_number"] in counts:
                    counts[ev["zone_number"]] += 1
            for z in zones:
                z["mistakes"] = counts[z["zone_number"]]

            return {
                "game": game,
                "mistakes": [dict(e) for e in events],
                "zone_summary": zones,
            }

    # ------------------------------------------------------------------
    # CSV EXPORT & SIMULATION CLEANUP
    # ------------------------------------------------------------------
    @staticmethod
    def _csv_safe(val: Any) -> Any:
        """Prevent CSV spreadsheet formula injection on string cells."""
        if isinstance(val, str) and val and val[0] in ("=", "+", "-", "@", "\t", "\r"):
            return f"'{val}"
        return val

    def export_games_csv(
        self,
        player_id: int | None = None,
        difficulty: str = "All",
        scope: str = "all",
    ) -> str:
        scope_sql, scope_params = self._scope_clause(scope, "g")
        clauses = []
        params: list[Any] = list(scope_params)
        if player_id is not None:
            clauses.append("AND g.player_id = ?")
            params.append(player_id)
        if difficulty in ("Easy", "Medium", "Hard"):
            clauses.append("AND g.difficulty = ?")
            params.append(difficulty)

        with self.db.connection() as conn:
            rows = conn.execute(
                f"""
                SELECT
                    g.id, g.game_uuid, p.player_code, p.name AS player_name,
                    g.difficulty, g.zone_count, g.timer_mode, g.status,
                    g.start_time, g.finish_time, g.duration_seconds,
                    g.mistake_count, g.accuracy_percent, g.result, g.source
                FROM games g
                JOIN players p ON p.id = g.player_id
                WHERE 1=1 {scope_sql} {' '.join(clauses)}
                ORDER BY g.id DESC
                """,
                params,
            ).fetchall()

        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow([
            "Game ID", "Game UUID", "Player ID", "Player Name", "Difficulty",
            "Zones", "Timer Mode", "Status", "Start Time", "Finish Time",
            "Duration (s)", "Mistakes", "Accuracy (%)", "Result", "Source",
        ])
        for r in rows:
            writer.writerow([
                self._csv_safe(v) for v in (
                    r["id"], r["game_uuid"], r["player_code"], r["player_name"], r["difficulty"],
                    r["zone_count"], r["timer_mode"], r["status"], r["start_time"], r["finish_time"] or "",
                    r["duration_seconds"], r["mistake_count"], r["accuracy_percent"], r["result"], r["source"],
                )
            ])
        return buf.getvalue()

    def clear_simulated_data(self) -> int:
        with self.db.connection() as conn:
            cur = conn.execute("DELETE FROM games WHERE is_simulated = 1")
            return int(cur.rowcount)
