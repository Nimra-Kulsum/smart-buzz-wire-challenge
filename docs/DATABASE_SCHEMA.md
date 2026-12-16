# SQLite Database Schema — Data-Driven Buzz Wire Game

Database location (local app only): `backend/database/buzz_wire.db` (SQLite 3 with `PRAGMA foreign_keys = ON` and `PRAGMA journal_mode = WAL`).

---

## 1. Tables & Columns

### `players`
Stores registered players and assigns each a unique ID code (`BW-0001`, `BW-0002`, ...).
- `id` (`INTEGER PRIMARY KEY AUTOINCREMENT`)
- `player_code` (`TEXT UNIQUE NOT NULL`) — e.g. `BW-0001`
- `name` (`TEXT NOT NULL`)
- `email_or_tag` (`TEXT NOT NULL DEFAULT ''`)
- `notes` (`TEXT NOT NULL DEFAULT ''`)
- `created_at` (`TEXT NOT NULL`)

### `games`
Stores every game session, timer result, difficulty, and whether it came from real hardware or simulation.
- `id` (`INTEGER PRIMARY KEY AUTOINCREMENT`)
- `game_uuid` (`TEXT UNIQUE NOT NULL`)
- `player_id` (`INTEGER NOT NULL`, `FOREIGN KEY -> players(id) ON DELETE CASCADE`)
- `difficulty` (`TEXT NOT NULL CHECK IN ('Easy', 'Medium', 'Hard')`)
- `zone_count` (`INTEGER NOT NULL DEFAULT 4 CHECK IN (3, 4)`)
- `timer_mode` (`TEXT NOT NULL DEFAULT 'ELAPSED' CHECK IN ('ELAPSED', 'COUNTDOWN')`)
- `time_limit_seconds` (`REAL DEFAULT NULL`) — `120.0` (Easy), `90.0` (Medium), `60.0` (Hard) in Countdown mode
- `status` (`TEXT NOT NULL CHECK IN ('READY', 'PLAYING', 'PAUSED', 'FINISHED', 'ABORTED')`)
- `start_time` (`TEXT NOT NULL`)
- `finish_time` (`TEXT DEFAULT NULL`)
- `duration_seconds` (`REAL NOT NULL DEFAULT 0.0`)
- `mistake_count` (`INTEGER NOT NULL DEFAULT 0`)
- `accuracy_percent` (`REAL NOT NULL DEFAULT 100.0`)
- `result` (`TEXT NOT NULL CHECK IN ('IN_PROGRESS', 'WIN', 'TIMEOUT', 'ABORTED')`)
- `source` (`TEXT NOT NULL CHECK IN ('HARDWARE', 'SIMULATION')`)
- `is_simulated` (`INTEGER NOT NULL DEFAULT 0`) — `0` = Arduino hardware, `1` = Simulated mode

### `mistake_events`
Logs every individual wire contact with the exact zone and game timestamp.
- `id` (`INTEGER PRIMARY KEY AUTOINCREMENT`)
- `game_id` (`INTEGER NOT NULL`, `FOREIGN KEY -> games(id) ON DELETE CASCADE`)
- `zone_number` (`INTEGER NOT NULL CHECK (zone_number BETWEEN 1 AND 4)`)
- `zone_name` (`TEXT NOT NULL`)
- `elapsed_seconds` (`REAL NOT NULL DEFAULT 0.0`)
- `recorded_at` (`TEXT NOT NULL`)
- `is_simulated` (`INTEGER NOT NULL DEFAULT 0`)

### `zones`
Reference metadata for the 4 track difficulty zones:
- `1`: `Zone 1 – Easy Curve` (`Easy`, `#10B981`)
- `2`: `Zone 2 – Sharp Corner` (`Medium`, `#F59E0B`)
- `3`: `Zone 3 – Narrow Zig-Zag` (`Hard`, `#F97316`)
- `4`: `Zone 4 – Final Challenge` (`Expert`, `#EF4444`)

### `app_settings`
Key-value persistence for dashboard preferences:
- `zone_count` (`"4"` or `"3"`)
- `audio_volume` (`"0.80"`)
- `audio_muted` (`"0"` or `"1"`)
- `serial_port` (`"AUTO"` or `"COMx"`)
- `serial_baud` (`"115200"`)

---

## 2. Accuracy & Leaderboard Calculations

- **Player Accuracy (%):**
  - If `result == 'ABORTED'`: `0.0%`
  - Otherwise: `round(100.0 * zone_count / (zone_count + mistake_count), 1)`
    *(Example on 4 zones: 0 mistakes = `100.0%`, 1 mistake = `80.0%`, 4 mistakes = `50.0%`.)*
- **Leaderboard Composite Score (`Best Overall`):**
  - `round(avg_accuracy * 0.65 + max(0.0, 100.0 - best_time * 0.6) * 0.35, 1)`
