# Development Roadmap — Smart Buzz Wire Challenge System

This project is built incrementally across **8 verified phases**. Each phase produces runnable files, clear beginner instructions, and verification checks before advancing.

---

## Phase 1: Workspace, Structure & Blueprint *(Completed in this step)*
- Inspect local Python/Git environment and initialize isolated project folder.
- Create structured directories for `backend/`, `frontend/`, `firmware/`, `audio/`, `docs/`, `tests/`, and `scripts/`.
- Create `README.md`, `requirements.txt`, `.gitignore`, `.env.example`, `docs/ARCHITECTURE.md`, `docs/ROADMAP.md`, `DEVELOPMENT_LOG.md`, and `PROJECT_STATUS.md`.

## Phase 2: Flask Backend & SQLite REST API
- Implement SQLite schema (`players`, `games`, `mistake_events`, `zone_stats`, `hardware_status`).
- Implement input validation, error handling, and transactional DB operations.
- Implement REST API endpoints:
  - Player CRUD (`/api/players`)
  - Game lifecycle (`/api/games/start`, `/api/games/mistake`, `/api/games/finish`, `/api/games/reset`, `/api/games/live`, `/api/games/history`)
  - Analytics & Leaderboard (`/api/analytics/summary`, `/api/analytics/daily`, `/api/analytics/zones`, `/api/leaderboard`)
  - Hardware status & heartbeat (`/api/hardware/heartbeat`, `/api/hardware/status`)
  - CSV report export (`/api/export/csv`)
- Verify all endpoints with Python tests / HTTP test client.

## Phase 3: Arcade Web Dashboard (Frontend)
- Build responsive dark-navy arcade UI with cyan, electric blue, green, yellow, and red accents.
- Build dashboard views/sections:
  - Home KPI summary (Average Time, Success %, Total Mistakes, Most Difficult Zone)
  - Live Game Monitor (real-time timer, active zone, state badge, mistake feed)
  - Four-Zone Analytics & Daily/Overall Charts (Chart.js)
  - Player Management, Game History, Leaderboard, CSV Export button
  - Hardware Connection Status indicator & Demo Mode banner
- Connect frontend JavaScript cleanly to live Flask APIs (zero fake hardcoded numbers).

## Phase 4: ESP32 Firmware (Local Gameplay Engine)
- Write modular Arduino C++ firmware in `firmware/smart_buzz_wire/`:
  - Verified GPIO definitions (Zone 1–4, Finish Pad, START/RESET, Red/Yellow/Green LEDs, I2C LCD, DFPlayer UART2)
  - 6-state machine (`IDLE`, `READY`, `STARTED`, `MISTAKE_DETECTED`, `FINISHED`, `RESET`)
  - Non-blocking `millis()` debounce & first-touch priority tie-breaker
  - Penalty delay handling
  - DFPlayer Mini commands for `001.mp3`, `002.mp3`, `003.mp3`
  - 16x2 I2C LCD display formatting

## Phase 5: ESP32 <-> Flask Wi-Fi Telemetry & Offline Resilience
- Add Wi-Fi connection manager with automatic non-blocking reconnect.
- Send heartbeat every 5 seconds and game events (`start`, `mistake`, `finish`, `reset`) via HTTP JSON POST.
- Implement offline resilience: if Wi-Fi is down, gameplay continues locally on ESP32 and events queue/retry gracefully without blocking the player.

## Phase 6: Software Demo / Simulation Mode
- Implement a dedicated simulation engine in Python (`backend/services/simulator.py`) and API endpoints (`/api/simulation/*`).
- Allow full end-to-end testing in the browser without physical hardware:
  - Simulate START, Zone 1–4 mistakes, FINISH, RESET, or run an automated realistic demo game.
  - Clearly label simulated records (`SIMULATION` badge) and provide one-click "Clear Demo Data" so real exhibition data stays clean.

## Phase 7: Beginner Hardware Assembly & Wiring Guide
- Write step-by-step hardware docs in `docs/hardware/`:
  - Complete Component List (BOM) with estimated INR prices
  - Exact ESP32 DevKit V1 pinout & safety rules
  - Full wiring guide (Zone isolation, Finish Pad, DFPlayer Mini, 16x2 LCD + Level Shifter, LEDs, Buttons, 5V Power Supply)
  - ASCII/Mermaid wiring diagrams
  - microSD card & MP3 preparation guide
  - Physical board construction instructions
  - Arduino IDE setup, library installation, and firmware upload guide
  - Hardware troubleshooting checklist

## Phase 8: Software Testing, Verification & Final Delivery
- Write comprehensive `pytest` suite (`tests/`) covering DB integrity, API validation, analytics calculations, CSV export, and simulation flow.
- Start the Flask server, verify live endpoints and dashboard rendering, fix any bugs found, and update `PROJECT_STATUS.md` & `DEVELOPMENT_LOG.md`.
