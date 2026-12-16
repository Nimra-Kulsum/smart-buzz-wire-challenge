# Faculty Demonstration Guide (5–7 Minute Live Walkthrough)

Use this step-by-step script when demonstrating the **Data-Driven Buzz Wire Game** to faculty evaluators.

---

## Before Entering the Presentation / Lab

1. Start the local application in PowerShell:
   ```powershell
   cd C:\Users\0011TU\.gemini\antigravity\scratch\smart-buzz-wire-challenge
   .\.venv\Scripts\python.exe -m backend.app
   ```
2. Open **`http://127.0.0.1:5000`** in Edge or Chrome.
3. Optional: Pair your Bluetooth speaker (or turn laptop volume up to ~70%).
4. Optional (for Public Demo showcase): Open a second terminal and run `public_demo/app.py` on `http://127.0.0.1:5050` (or open your deployed Render/PythonAnywhere URL once deployed).

---

## Step-by-Step Live Faculty Demo

### Step 1: Project Architecture & Hardware Overview (1 min)
- Show [docs/diagrams/arduino_software_architecture.png](diagrams/arduino_software_architecture.png) and [docs/diagrams/arduino_hardware_connection.png](diagrams/arduino_hardware_connection.png).
- Explain: *"The Arduino Uno connects via USB Serial to read isolated track zones (`D2–D5`) and a dedicated Finish Pad (`D6`). My Windows 11 laptop runs the Python Flask server, SQLite database, laptop/Bluetooth audio engine, and Chart.js analytics dashboard."*
- **Be honest about hardware status:** *"Today I am demonstrating the complete software application using Simulated Hardware Mode because physical Arduino assembly and live hardware verification are the next manual step."*

### Step 2: Player Registration & Audio Check (1 min)
- Open **Player Management** (`/players`) → register a faculty/demo player (e.g., `"Faculty Demo"` → auto-assigned `BW-0001`).
- Go to **Live Game** (`/live`) → click **Test Start** and **Test Mistake** under **Laptop Audio & Volume** so faculty hears crisp audio from your laptop or Bluetooth speaker.

### Step 3: Live Simulated Game Walkthrough (2 mins)
- On **Live Game**, notice **Arduino: Disconnected** accurately reflects that no USB board is plugged in.
- Toggle **Enable** on **Simulated Hardware Mode**.
- Click **Start Game** (starting chime plays, timer begins counting).
- Click **Pause** (timer freezes accurately) → click **Resume**.
- Click **Hit Zone 2** and **Hit Zone 3** (immediate mistake buzz plays, mistake count increments, live zone cards highlight red, and event feed logs timestamps).
- Click **Touch Finish** (victory music plays, timer stops, accuracy computes automatically).
- Click **View Game Result** to show the zone-by-zone scorecard.

### Step 4: Analytics, Leaderboard & Reports (1.5 mins)
- Open **Overview** (`/`) and **Analytics** (`/analytics`) to show live SQLite-calculated KPIs and Chart.js visualizations.
- Open **Leaderboard** (`/leaderboard`) and toggle **Fastest Completion** / **Difficulty** filter.
- Open **Reports** (`/reports`) and click **Download All Games (CSV)** or **Print Performance Summary**.

### Step 5: Public Demo Showcase & Data Isolation (1 min)
- Switch to the **Public Demo** (`public_demo/`, `http://127.0.0.1:5050` or your deployed URL).
- Explain: *"This separate public demo lets anyone explore sample data and a browser-based simulator on their phone or laptop—completely isolated from my local SQLite database and Arduino USB ports."*
