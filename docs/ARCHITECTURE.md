# System Architecture — Smart Buzz Wire Challenge System

## 1. High-Level System Overview

The **Smart Buzz Wire Challenge System** uses an **edge-first IoT architecture**. The ESP32 DevKit V1 executes all real-time gameplay locally (contact sensing, audio playback, LCD updates, LED feedback, timer, and penalty cooldowns) so the physical arcade unit never freezes if Wi-Fi drops. Simultaneously, the ESP32 pushes structured JSON telemetry over HTTP to a Python Flask backend, which persists game records in SQLite and powers a real-time arcade analytics dashboard.

```text
+-------------------------------------------------------------------+
|                   PHYSICAL GAME LAYER (ESP32)                     |
|                                                                   |
|  [Metal Loop (GND)] ---> touches ---> [Zone 1..4 / Finish Pad]    |
|                                             | (3.3V INPUT_PULLUP) |
|  [START / RESET Buttons] -------------> [ESP32 DevKit V1]         |
|                                         |       |       |         |
|                     UART2 (9600) -------+       |       +-- GPIO  |
|                          v                      |             v   |
|                    [DFPlayer Mini]       I2C (3.3V<->5V)   [LEDs] |
|                     + microSD + 3W Spk      [16x2 LCD]     R/Y/G  |
+-------------------------------------------------------------------+
                                 |
                    Wi-Fi HTTP/JSON Telemetry
             (Heartbeat, Start, Mistake, Finish, Reset)
                                 v
+-------------------------------------------------------------------+
|                   BACKEND & STORAGE LAYER (FLASK)                 |
|                                                                   |
|  [REST API + Validation] ---> [Service Layer] ---> [SQLite DB]    |
|   - /api/games/*              - Analytics          - players      |
|   - /api/players/*            - CSV Export         - games        |
|   - /api/hardware/*           - Simulator          - mistake_events|
|   - /api/analytics/*                               - zone_stats   |
+-------------------------------------------------------------------+
                                 |
                     Fetch API + JSON Polling
                                 v
+-------------------------------------------------------------------+
|                   PRESENTATION LAYER (WEB UI)                     |
|                                                                   |
|  Dark Arcade Dashboard (HTML5 + CSS3 + JS + Chart.js)             |
|  - Home Overview & KPIs       - Live Game Monitor                 |
|  - 4-Zone Mistake Analytics   - Leaderboard & Game History        |
|  - Player Management          - Hardware Status & Demo Simulator  |
+-------------------------------------------------------------------+
```

---

## 2. Electrical & Zone Isolation Architecture

### 2.1 Four-Zone Conductive Isolation
1. The copper/steel wire track is physically cut into **4 separate metal segments** mounted on non-conductive insulating standoffs (nylon spacers, hot-glue/epoxy insulated posts, or 3D-printed PLA/PETG mounts) with a small (~5–8 mm) insulated air-gap or non-conductive sleeve between adjacent zones:
   - **Zone 1 – Easy Curve**
   - **Zone 2 – Sharp Corner**
   - **Zone 3 – Narrow Zig-Zag**
   - **Zone 4 – Final Challenge**
2. Each zone segment connects to its own dedicated ESP32 GPIO configured as `INPUT_PULLUP` (resting state = `HIGH` / 3.3V).
3. **Common Contact Loop:** The handheld metal loop wand is wired to the ESP32 **GND** rail via a flexible silicone wire.
4. When the player's loop touches Zone $N$, it shorts Zone $N$'s GPIO to `GND`, pulling the pin `LOW` safely at **3.3V / < 1 mA**. Mains electricity is **never** connected to the track.

### 2.2 Dedicated Finish Pad Detection
- Reaching the end of Zone 4 alone does **not** trigger a finish (a player could otherwise accidentally skip or bounce at the wire end).
- Instead, a **dedicated Finish Contact Pad** (a small brass/copper plate or isolated metal rest ring mounted past Zone 4 on an insulating block) is wired to **GPIO 27** (`INPUT_PULLUP`).
- Touching the metal loop to the Finish Pad pulls **GPIO 27** `LOW`, triggering the `FINISHED` state cleanly and deterministically.

### 2.3 Simultaneous Multi-Zone Contact & Debouncing
- **Software Debouncing:** Each zone and button input uses a non-blocking `millis()` debounce filter (`50 ms` for buttons/contacts) plus a configurable penalty cooldown (`1500 ms`) after a mistake so one shaky contact does not register 10 false mistakes.
- **First-Touch Priority:** In each scan cycle, the firmware polls Zone 1 -> Zone 2 -> Zone 3 -> Zone 4 -> Finish Pad and immediately acts on the **first** newly detected active contact, preventing duplicate logging if the loop bridges an insulator between two adjacent zones.

### 2.4 5V / 3.3V Voltage Safety
- ESP32 GPIOs are **strictly 3.3V tolerant**.
- **16x2 I2C LCD:** Powered by `5V` for crisp backlight contrast, but connected to ESP32 `GPIO 21 (SDA)` and `GPIO 22 (SCL)` through a **4-channel bidirectional 3.3V–5V I2C logic level shifter** (e.g., BSS138 module) so 5V backpack pull-ups never reach ESP32 pins.
- **DFPlayer Mini:** Powered by `5V` regulated supply (`VCC` to `5V`, `GND` to common `GND`). Its `TX` outputs 3.3V logic directly to ESP32 `RX2 (GPIO 16)`. ESP32 `TX2 (GPIO 17)` connects to DFPlayer `RX` through a **1 kΩ series resistor** to limit current and reduce UART buzz.

---

## 3. Verified ESP32 DevKit V1 Pin Mapping

All pins below are verified against both the **30-pin and 38-pin ESP32 DevKit V1 (ESP-WROOM-32)** layouts:
- **Avoids all SPI Flash pins:** GPIO 6, 7, 8, 9, 10, 11
- **Avoids all Boot-Strapping pins:** GPIO 0, 2, 5, 12, 15
- **Avoids UART0 upload/debug pins:** GPIO 1 (TX0), GPIO 3 (RX0)
- **Avoids input-only pins lacking internal pull-ups:** GPIO 34, 35, 36, 39

| Peripheral | Signal / Function | ESP32 GPIO | Mode | Notes |
| :--- | :--- | :--- | :--- | :--- |
| Zone 1 Wire | Easy Curve Contact | **GPIO 32** | `INPUT_PULLUP` | Active LOW when loop touches |
| Zone 2 Wire | Sharp Corner Contact | **GPIO 33** | `INPUT_PULLUP` | Active LOW when loop touches |
| Zone 3 Wire | Narrow Zig-Zag Contact | **GPIO 25** | `INPUT_PULLUP` | Active LOW when loop touches |
| Zone 4 Wire | Final Challenge Contact | **GPIO 26** | `INPUT_PULLUP` | Active LOW when loop touches |
| Finish Pad | Dedicated Finish Plate | **GPIO 27** | `INPUT_PULLUP` | Active LOW when loop touches |
| START Button | Start / Ready Trigger | **GPIO 14** | `INPUT_PULLUP` | Momentary push button to GND |
| RESET Button | Reset / Abort Trigger | **GPIO 13** | `INPUT_PULLUP` | Momentary push button to GND |
| Red LED | Mistake Indicator | **GPIO 23** | `OUTPUT` | Via 220Ω–330Ω resistor to GND |
| Yellow LED | Warning / Cooldown / Sync | **GPIO 19** | `OUTPUT` | Via 220Ω–330Ω resistor to GND |
| Green LED | Victory / Ready Indicator | **GPIO 18** | `OUTPUT` | Via 220Ω–330Ω resistor to GND |
| 16x2 I2C LCD | I2C SDA | **GPIO 21** | I2C Data | Via 3.3V–5V level shifter |
| 16x2 I2C LCD | I2C SCL | **GPIO 22** | I2C Clock | Via 3.3V–5V level shifter |
| DFPlayer Mini | ESP32 RX2 <- DF TX | **GPIO 16** | UART2 RX | 9600 baud |
| DFPlayer Mini | ESP32 TX2 -> DF RX | **GPIO 17** | UART2 TX | Via 1 kΩ series resistor |
| DFPlayer Mini | BUSY Status (Optional) | **GPIO 4** | `INPUT_PULLUP` | LOW while MP3 is playing |

---

## 4. Firmware State Machine

```text
   +--------+   START btn    +---------+  auto (after chime)  +-----------+
   |  IDLE  | -------------> |  READY  | -------------------> |  STARTED  |
   +--------+                +---------+                      +-----------+
       ^                                                        |       |
       |                                        Zone 1-4 touch  |       | Finish Pad
       |                                                        v       v
   +--------+    auto / RESET btn                         +----------+  +----------+
   | RESET  | <------------------------------------------ | MISTAKE_ |  | FINISHED |
   +--------+                                             | DETECTED |  +----------+
       ^                                                  +----------+       |
       |                                                        |            |
       +----------------(timeout / RESET)-----------------------+------------+
                        (after penalty delay, MISTAKE_DETECTED returns -> STARTED)
```

Exact State Names:
1. `IDLE` — Waiting for visitor; Green LED pulses/standby, LCD shows attract screen.
2. `READY` — START pressed; plays `001.mp3`, initializes local timer & zeroed counters, notifies backend (`/api/games/start`).
3. `STARTED` — Active gameplay; live timer running on LCD, polling Zones 1–4 and Finish Pad.
4. `MISTAKE_DETECTED` — Zone contact detected; plays `002.mp3`, Red LED ON, increments total & zone mistake counter, displays zone name on LCD, queues/sends `/api/games/mistake`, waits penalty cooldown (`1500 ms`), then resumes `STARTED`.
5. `FINISHED` — Finish Pad touched; stops timer, plays `003.mp3`, Green LED ON, displays final time & mistakes on LCD, sends `/api/games/finish`.
6. `RESET` — RESET pressed (or post-finish reset); resets counters, turns off alarm LEDs, notifies `/api/games/reset` if active game aborted, returns to `IDLE`.

---

## 5. SQLite Database Schema

Four normalized tables inside `backend/database/buzz_wire.db`:

1. **`players`**
   - `id` (INTEGER PK), `name` (TEXT UNIQUE/NOT NULL), `email_or_tag` (TEXT), `created_at` (TEXT ISO-8601)
2. **`games`**
   - `id` (INTEGER PK), `game_uuid` (TEXT UNIQUE), `player_id` (INTEGER FK -> players.id), `status` (TEXT: `READY`, `STARTED`, `FINISHED`, `ABORTED`), `start_time` (TEXT), `finish_time` (TEXT), `duration_seconds` (REAL), `mistake_count` (INTEGER), `result` (TEXT: `WIN`, `ABORTED`, `IN_PROGRESS`), `source` (TEXT: `HARDWARE` or `SIMULATION`), `is_simulated` (INTEGER 0/1)
3. **`mistake_events`**
   - `id` (INTEGER PK), `game_id` (INTEGER FK -> games.id), `zone_number` (INTEGER 1..4), `zone_name` (TEXT), `elapsed_seconds` (REAL), `recorded_at` (TEXT), `is_simulated` (INTEGER 0/1)
4. **`zone_stats`**
   - `zone_number` (INTEGER PK 1..4), `zone_name` (TEXT), `difficulty_label` (TEXT), `total_mistakes` (INTEGER) — kept consistent with `mistake_events` via transactional updates or database views/queries.
5. **`hardware_status`**
   - `device_id` (TEXT PK), `ip_address` (TEXT), `firmware_version` (TEXT), `current_state` (TEXT), `wifi_rssi` (INTEGER), `last_heartbeat` (TEXT).

> **Data Integrity Rule:** Dashboard analytics default to **real database records** (`hardware` or `all` toggle clearly visible), and simulated games are explicitly tagged `is_simulated = 1` / `source = 'SIMULATION'` with clear UI badges so real and demo metrics are never conflated.
