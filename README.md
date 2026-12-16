# Data-Driven Buzz Wire Challenge System

**An Interactive Multi-Zone Steady-Hand Game Using Arduino Uno, USB Serial, Laptop Audio, SQLite, and Web Analytics**

---

## 1. Project Overview

The **Data-Driven Buzz Wire Challenge System** turns a physical steady-hand buzz wire track into an interactive exhibition game with live analytics. Players guide a grounded metal loop along a conductive wire track divided into **3 or 4 electrically isolated difficulty zones** (`Zone 1 – Easy Curve`, `Zone 2 – Sharp Corner`, `Zone 3 – Narrow Zig-Zag`, `Zone 4 – Final Challenge`) toward a dedicated **Finish Pad**.

Your **Windows 11 laptop** runs the complete Python Flask application, SQLite database, laptop/Bluetooth speaker audio engine, and responsive web dashboard. An **Arduino Uno** connects to the laptop over USB to detect physical zone contacts and finish touches.

> **Honest Project Status:**
> - **Local Software Application (`backend/` + `frontend/`):** Implemented & verified (`14/14` automated tests passed).
> - **Public Demo Dashboard (`public_demo/`):** Implemented & verified locally; ready for free cloud deployment on Render.com or PythonAnywhere (**not yet deployed online**).
> - **Physical Arduino Hardware:** Firmware (`firmware/buzz_wire_uno/buzz_wire_uno.ino`) and wiring docs are prepared, but **physical Arduino Uno hardware has NOT been connected or physically tested yet**.

---

## 2. Two Separate Applications Inside This Repository

1. **Local Live Hardware & Analytics App** (`backend/app.py`, port `5000`)
   - Full player registration, Start/Pause/Reset game controls, live timer, SQLite persistence (`backend/database/buzz_wire.db`), laptop/Bluetooth speaker audio (`pygame`), Arduino Uno USB Serial listener (`pyserial`), and Simulated Hardware Mode.
2. **Isolated Public Demo Dashboard** (`public_demo/app.py`, port `5050` locally / cloud-ready)
   - Read-only `SAMPLE / DEMO` players and sessions + browser-based interactive simulator with Web Audio sounds. Never touches your local SQLite database, laptop files, or COM ports.

---

## 3. Quick Start on Windows 11 (Copy & Paste)

### Start the Local Application (Port `5000`)
1. Open **PowerShell**.
2. Copy and paste these two lines:
   ```powershell
   cd C:\Users\0011TU\.gemini\antigravity\scratch\smart-buzz-wire-challenge
   .\.venv\Scripts\python.exe -m backend.app
   ```
3. Open Edge or Chrome and visit **`http://127.0.0.1:5000`**.

### Preview the Public Demo Locally (Port `5050`)
```powershell
cd C:\Users\0011TU\.gemini\antigravity\scratch\smart-buzz-wire-challenge\public_demo
..\.venv\Scripts\python.exe app.py
```
Then visit **`http://127.0.0.1:5050`**.

---

## 4. Complete Documentation Index

| Deliverable | File Location |
| :--- | :--- |
| **Software Installation Guide (Windows 11)** | [docs/INSTALLATION_GUIDE_WINDOWS.md](docs/INSTALLATION_GUIDE_WINDOWS.md) |
| **User Manual (All 8 Dashboard Pages)** | [docs/USER_MANUAL.md](docs/USER_MANUAL.md) |
| **Arduino Uno Integration & Pin Guide** | [docs/hardware/ARDUINO_UNO_LAPTOP_GUIDE.md](docs/hardware/ARDUINO_UNO_LAPTOP_GUIDE.md) |
| **120 × 60 cm Board Construction Plan** | [docs/hardware/BOARD_CONSTRUCTION_120x60_PLAN.md](docs/hardware/BOARD_CONSTRUCTION_120x60_PLAN.md) |
| **120 × 60 cm Construction Drawing** | [docs/diagrams/board_construction_120x60.png](docs/diagrams/board_construction_120x60.png) |
| **Database Schema & Accuracy Formula** | [docs/DATABASE_SCHEMA.md](docs/DATABASE_SCHEMA.md) |
| **Faculty Demonstration Script** | [docs/FACULTY_DEMO_GUIDE.md](docs/FACULTY_DEMO_GUIDE.md) |
| **Final Quality & Testing Report** | [TESTING_REPORT.md](TESTING_REPORT.md) |
| **Public Demo Cloud Deployment Guide** | [public_demo/README.md](public_demo/README.md) |
| **Software Architecture Diagram** | [docs/diagrams/arduino_software_architecture.png](docs/diagrams/arduino_software_architecture.png) |
| **Hardware-Software Connection Diagram** | [docs/diagrams/arduino_hardware_connection.png](docs/diagrams/arduino_hardware_connection.png) |

---

## 5. Folder Structure

```text
smart-buzz-wire-challenge/
├── audio/                        # Laptop WAV sound files (start.wav, mistake.wav, victory.wav)
├── backend/                      # Flask REST API, SQLite DB, Audio, Arduino Serial, GameEngine
├── docs/                         # Installation guide, User manual, DB schema, Diagrams, Hardware guide
├── firmware/buzz_wire_uno/       # Arduino Uno USB Serial sketch (.ino)
├── frontend/                     # Light-mode responsive dashboard UI + offline Chart.js
├── public_demo/                  # Standalone cloud-ready public demo + Render/WSGI configs
├── scripts/                      # Helper launchers & generators
├── tests/                        # Automated pytest suite (14 tests)
├── TESTING_REPORT.md             # Complete QA, security & verification report
└── README.md                     # This file
```
