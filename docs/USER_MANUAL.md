# User Manual — Data-Driven Buzz Wire Dashboard

Welcome! This manual explains every page and button in your **Smart Buzz Wire Challenge** web dashboard (`http://127.0.0.1:5000`).

---

## Top Bar Controls (Visible on Every Page)

- **Data Scope Selector (`Data: All Sessions` / `Arduino Hardware Only` / `Simulated Only`):** Filters Overview, Players, Analytics, Leaderboard, and History so you can keep real Arduino games completely separate from simulated test runs.
- **Arduino Status Pill:** Shows `Arduino: Disconnected` (grey) until a real Arduino Uno is connected via USB (`Arduino: COMx` in green).
- **Game Status Pill:** Shows `Game: IDLE`, `PLAYING`, or `PAUSED`.

---

## Page-by-Page Guide

### 1. Overview (`/`)
- Displays 6 live KPI cards: **Registered Players**, **Games Completed**, **Avg Completion Time**, **Total Mistakes**, **Average Accuracy**, and **Best Player**.
- Shows the **Zone Mistake Snapshot** chart and the **Recent Game Sessions** table.

### 2. Live Game (`/live`)
1. **Register or Select Player:** Pick an existing player from the dropdown or type a name in **Quick Add New Player** and click **+ Add** (auto-assigns `BW-0001`, etc.).
2. **Choose Settings:** Select **Difficulty** (`Easy`, `Medium`, `Hard`), **Track Zones** (`4` or `3`), and **Timer Mode** (`Elapsed Stopwatch` or `Difficulty Countdown`).
3. **Arduino USB Connection Panel:**
   - Click **Scan Ports** to list detected Windows COM ports.
   - Select your port (or `AUTO`) and click **Connect USB**.
4. **Laptop Audio & Volume Panel:**
   - Adjust the **Master Volume** slider (`0–100%`), click **Mute**, or press **Test Start / Test Mistake / Test Victory** to verify your laptop or Bluetooth speaker output.
5. **Simulated Hardware Mode (Test Without Arduino):**
   - Check **Enable** under **Simulated Hardware Mode**, click **Start Game**, then click **Hit Zone 1..4** and **Touch Finish** to simulate an entire round. Simulated rounds are tagged `SIMULATED` in SQLite.
6. **Game Controls:** Use **Start Game**, **Pause**, **Resume**, and **Reset** anytime. After finishing, click **View Game Result** to inspect the detailed scorecard.

### 3. Player Management (`/players`)
- Add new players with optional tags/notes.
- Use the search box to find any player by name or `BW-XXXX` ID.
- Click **View** on any row to load their **Player Profile** and **Previous Sessions**.
- Check **2 or more players** and click **Compare Selected** to view a side-by-side Chart.js comparison.

### 4. Analytics (`/analytics`)
- Displays **Most Challenging Zone**, **Avg Mistakes / Player**, and 5 interactive Chart.js charts:
  - *Mistakes by Zone*
  - *Completion Time Comparison*
  - *Player Performance Charts*
  - *Difficulty Comparison*
  - *Accuracy Trends*

### 5. Leaderboard (`/leaderboard`)
- View the Top-3 podium cards and full ranked table.
- Switch ranking criteria (**Best Overall**, **Fastest Completion**, **Fewest Mistakes**) and filter by **Difficulty** (`All`, `Easy`, `Medium`, `Hard`).

### 6. Game History (`/history`)
- Search and filter every recorded session by player, difficulty, and final result (`WIN`, `TIMEOUT`, `ABORTED`).
- Click **Clear Simulated Records** whenever you want to wipe test runs before an exhibition.

### 7. Reports & Export (`/reports`)
- Download **All Games (CSV)** or **Export All Results (JSON)**.
- Select any individual player to preview their printable scorecard and click **Print Performance Summary** (automatically hides navigation menus when printing/saving as PDF).

### 8. Latest Results (`/results`)
- Shows the full scorecard of the latest (or clicked) game, including zone-by-zone hits and the exact timestamp of every mistake.
