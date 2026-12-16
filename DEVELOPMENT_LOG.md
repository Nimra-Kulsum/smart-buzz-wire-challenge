# Development Log — Smart Buzz Wire Challenge System

This log records every phase, design decision, file created, and verification run during project development.

---

## [2026-12-13] Phase 1 — Workspace Inspection & Project Foundation

### Actions Completed
1. Inspected local environment:
   - OS: Windows
   - Python: `3.12.10`
   - pip: `25.0.1`
   - Git: `2.56.1`
2. Created a completely new, isolated project directory at:
   `C:\Users\0011TU\.gemini\antigravity\scratch\smart-buzz-wire-challenge`
3. Created modular folder hierarchy:
   - `backend/` (`database/`, `routes/`, `services/`)
   - `frontend/` (`templates/`, `static/css/`, `static/js/`, `static/assets/`)
   - `firmware/smart_buzz_wire/`
   - `audio/`
   - `docs/hardware/`
   - `tests/`
   - `scripts/`
4. Authored foundational documentation and configuration:
   - `README.md`
   - `requirements.txt`
   - `.gitignore`
   - `.env.example`
   - `audio/README.md`
   - `docs/ARCHITECTURE.md`
   - `docs/ROADMAP.md`
   - `PROJECT_STATUS.md`

### Key Architectural Decisions Verified in Phase 1
- **Pin Safety (ESP32 DevKit V1):** Selected GPIOs `32, 33, 25, 26` (Zones 1–4), `27` (Finish Pad), `14, 13` (START/RESET), `23, 19, 18` (R/Y/G LEDs), `21, 22` (I2C LCD), `16, 17, 4` (DFPlayer UART2 + BUSY). Avoided all SPI flash pins (`6–11`), all boot-strapping pins (`0, 2, 5, 12, 15`), UART0 upload pins (`1, 3`), and input-only pins lacking internal pull-ups (`34, 35, 36, 39`).
- **5V Isolation:** Specified a 3.3V–5V bidirectional I2C logic level shifter for the 16x2 LCD backpack and a 1 kΩ series resistor on DFPlayer RX.
- **Physical Hardware Status:** Not yet connected or physically tested; software simulation mode will be built in Phase 6 to allow full software testing prior to physical hardware assembly.

### Next Step
- **Phase 2:** Build Flask backend, SQLite database schema, and validated REST API.

---

## [2026-12-16] Arduino Uno + Laptop Audio + Light Analytics Dashboard Build

### Actions Completed
1. Audited all existing project files and aligned implementation with the **Arduino Uno (USB Serial) + Windows 11 Laptop (All Software & Laptop/Bluetooth Audio)** architecture without deleting earlier proposal deliverables.
2. Installed `pyserial` and `pygame` into `.venv` and downloaded local `Chart.js` (`frontend/static/js/chart.umd.min.js`) for offline exhibition operation.
3. Generated default arcade WAV audio files (`audio/start.wav`, `audio/mistake.wav`, `audio/victory.wav`).
4. Implemented SQLite thread-safe database (`backend/database/db.py`), laptop audio service (`backend/services/audio_service.py`), Arduino USB Serial bridge (`backend/services/serial_service.py`), pause-aware game state engine (`backend/services/game_engine.py`), analytics/CSV service (`backend/services/analytics_service.py`), and Flask API/pages (`backend/app.py`, `backend/routes/`).
5. Built responsive light-mode dashboard UI (`frontend/templates/` & `frontend/static/`) covering Overview, Live Game, Player Management, Analytics, Leaderboard, Game History, Reports, and Game Results.
6. Added Arduino Uno sketch (`firmware/buzz_wire_uno/buzz_wire_uno.ino`) and Windows 11 setup guide (`docs/hardware/ARDUINO_UNO_LAPTOP_GUIDE.md`).
