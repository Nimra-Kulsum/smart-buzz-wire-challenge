"""
SQLite database layer for the Data-Driven Buzz Wire Challenge System.
Thread-safe for concurrent Flask HTTP handlers and background Arduino USB Serial events.
"""

from __future__ import annotations

import os
import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Iterator

DEFAULT_DB_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "buzz_wire.db")
)

ZONE_DEFAULTS = [
    (1, "Zone 1 – Easy Curve", "Easy", "#10B981"),
    (2, "Zone 2 – Sharp Corner", "Medium", "#F59E0B"),
    (3, "Zone 3 – Narrow Zig-Zag", "Hard", "#F97316"),
    (4, "Zone 4 – Final Challenge", "Expert", "#EF4444"),
]

SETTINGS_DEFAULTS = {
    "zone_count": "4",
    "audio_volume": "0.80",
    "audio_muted": "0",
    "serial_port": "AUTO",
    "serial_baud": "115200",
}


def utc_now_iso() -> str:
    """Return current UTC ISO-8601 timestamp with seconds precision."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def local_now_display() -> str:
    """Return local ISO-8601 timestamp string for clean display and storage."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class DatabaseManager:
    """Thread-safe SQLite manager with WAL mode and schema initialization."""

    def __init__(self, db_path: str | None = None) -> None:
        self.db_path = db_path or os.getenv("DATABASE_PATH", DEFAULT_DB_PATH)
        os.makedirs(os.path.dirname(os.path.abspath(self.db_path)), exist_ok=True)
        self._lock = threading.RLock()
        self.init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, check_same_thread=False, timeout=15.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("PRAGMA journal_mode = WAL;")
        return conn

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        """Yield a locked SQLite connection that commits on success or rolls back on error."""
        with self._lock:
            conn = self._connect()
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()

    def init_schema(self) -> None:
        """Create required tables and seed zone/settings reference rows."""
        with self.connection() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS players (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_code TEXT NOT NULL UNIQUE,
                    name TEXT NOT NULL,
                    email_or_tag TEXT NOT NULL DEFAULT '',
                    notes TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS games (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    game_uuid TEXT NOT NULL UNIQUE,
                    player_id INTEGER NOT NULL,
                    difficulty TEXT NOT NULL CHECK (difficulty IN ('Easy', 'Medium', 'Hard')),
                    zone_count INTEGER NOT NULL DEFAULT 4 CHECK (zone_count IN (3, 4)),
                    timer_mode TEXT NOT NULL DEFAULT 'ELAPSED' CHECK (timer_mode IN ('ELAPSED', 'COUNTDOWN')),
                    time_limit_seconds REAL DEFAULT NULL,
                    status TEXT NOT NULL CHECK (status IN ('READY', 'PLAYING', 'PAUSED', 'FINISHED', 'ABORTED')),
                    start_time TEXT NOT NULL,
                    finish_time TEXT DEFAULT NULL,
                    duration_seconds REAL NOT NULL DEFAULT 0.0,
                    mistake_count INTEGER NOT NULL DEFAULT 0,
                    accuracy_percent REAL NOT NULL DEFAULT 100.0,
                    result TEXT NOT NULL DEFAULT 'IN_PROGRESS'
                        CHECK (result IN ('IN_PROGRESS', 'WIN', 'TIMEOUT', 'ABORTED')),
                    source TEXT NOT NULL DEFAULT 'HARDWARE' CHECK (source IN ('HARDWARE', 'SIMULATION')),
                    is_simulated INTEGER NOT NULL DEFAULT 0,
                    FOREIGN KEY (player_id) REFERENCES players(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS mistake_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    game_id INTEGER NOT NULL,
                    zone_number INTEGER NOT NULL CHECK (zone_number BETWEEN 1 AND 4),
                    zone_name TEXT NOT NULL,
                    elapsed_seconds REAL NOT NULL DEFAULT 0.0,
                    recorded_at TEXT NOT NULL,
                    is_simulated INTEGER NOT NULL DEFAULT 0,
                    FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS zones (
                    zone_number INTEGER PRIMARY KEY,
                    zone_name TEXT NOT NULL,
                    difficulty_label TEXT NOT NULL,
                    color_hex TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS app_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_games_player ON games(player_id);
                CREATE INDEX IF NOT EXISTS idx_games_status ON games(status, result);
                CREATE INDEX IF NOT EXISTS idx_mistakes_game ON mistake_events(game_id);
                CREATE INDEX IF NOT EXISTS idx_mistakes_zone ON mistake_events(zone_number);
                """
            )
            conn.executemany(
                """
                INSERT OR IGNORE INTO zones (zone_number, zone_name, difficulty_label, color_hex)
                VALUES (?, ?, ?, ?)
                """,
                ZONE_DEFAULTS,
            )
            for k, v in SETTINGS_DEFAULTS.items():
                conn.execute(
                    "INSERT OR IGNORE INTO app_settings (key, value) VALUES (?, ?)",
                    (k, v),
                )

    def get_setting(self, key: str, default: str | None = None) -> str | None:
        with self.connection() as conn:
            row = conn.execute("SELECT value FROM app_settings WHERE key = ?", (key,)).fetchone()
            return row["value"] if row else default

    def set_setting(self, key: str, value: Any) -> None:
        with self.connection() as conn:
            conn.execute(
                "INSERT INTO app_settings (key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, str(value)),
            )

    def get_all_settings(self) -> dict[str, str]:
        with self.connection() as conn:
            rows = conn.execute("SELECT key, value FROM app_settings").fetchall()
            return {r["key"]: r["value"] for r in rows}

    def get_zones(self, zone_count: int | None = None) -> list[dict[str, Any]]:
        if zone_count is None:
            zone_count = int(self.get_setting("zone_count", "4") or "4")
        with self.connection() as conn:
            rows = conn.execute(
                "SELECT zone_number, zone_name, difficulty_label, color_hex "
                "FROM zones WHERE zone_number <= ? ORDER BY zone_number ASC",
                (zone_count,),
            ).fetchall()
            return [dict(r) for r in rows]

    def generate_next_player_code(self, conn: sqlite3.Connection) -> str:
        row = conn.execute("SELECT COALESCE(MAX(id), 0) + 1 AS next_id FROM players").fetchone()
        next_num = int(row["next_id"])
        while True:
            candidate = f"BW-{next_num:04d}"
            exists = conn.execute(
                "SELECT 1 FROM players WHERE player_code = ?", (candidate,)
            ).fetchone()
            if not exists:
                return candidate
            next_num += 1
