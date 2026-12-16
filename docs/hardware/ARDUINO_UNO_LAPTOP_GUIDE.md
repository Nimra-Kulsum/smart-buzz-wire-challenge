# Arduino Uno + Windows 11 Laptop Setup Guide

## 1. Arduino Uno Pin Mapping

| Track / Component | Arduino Uno Pin | Mode | Connection |
| :--- | :--- | :--- | :--- |
| Zone 1 – Easy Curve | **D2** | `INPUT_PULLUP` | Wire to isolated Zone 1 metal track |
| Zone 2 – Sharp Corner | **D3** | `INPUT_PULLUP` | Wire to isolated Zone 2 metal track |
| Zone 3 – Narrow Zig-Zag | **D4** | `INPUT_PULLUP` | Wire to isolated Zone 3 metal track |
| Zone 4 – Final Challenge | **D5** | `INPUT_PULLUP` | Wire to Zone 4 (leave unconnected for 3-zone track) |
| Finish Pad | **D6** | `INPUT_PULLUP` | Wire to separate Finish metal plate |
| Optional Pause Button | **D7** | `INPUT_PULLUP` | Momentary switch to GND |
| Optional Reset Button | **D8** | `INPUT_PULLUP` | Momentary switch to GND |
| Handheld Metal Loop | **GND** | Common Ground | Flexible wire from loop handle to Arduino `GND` |

> **Important:**
> - **Fixed Physical Board Size:** **120.0 cm (Length) × 60.0 cm (Width)**. See [BOARD_CONSTRUCTION_120x60_PLAN.md](BOARD_CONSTRUCTION_120x60_PLAN.md) and [board_construction_120x60.png](../diagrams/board_construction_120x60.png) for the dimensioned top-view layout and material cutting list (internal track dimensions pending your approval).
> - **USB Serial Pins `D0` and `D1` are kept free** so USB communication with your laptop at `115200` baud works reliably.
> - **Electrically Isolate Each Zone:** Cut the metal track into 3 or 4 separate pieces joined by non-conductive spacers (nylon couplers/acrylic posts). Tape over one continuous wire will not isolate electricity.
> - **Low-Voltage Safety:** Powered strictly by your laptop's 5V USB port. Never connect mains AC electricity to the track.

---

## 2. Uploading the Sketch (Windows 11)

1. Install **Arduino IDE 2.x** from arduino.cc.
2. Plug your **Arduino Uno** into your Windows 11 laptop via USB.
3. Open `firmware/buzz_wire_uno/buzz_wire_uno.ino` in Arduino IDE.
4. Select **Tools → Board → Arduino AVR Boards → Arduino Uno**.
5. Select **Tools → Port → COMx (Arduino Uno)** *(if no COM port appears on a clone board, install the CH340 Windows 11 driver)*.
6. Click **Upload** (arrow icon) and wait for `Done uploading`.
7. **Close Arduino Serial Monitor** before connecting from the Python dashboard (only one app can hold a COM port at a time).

---

## 3. Running the Dashboard & Bluetooth Audio

1. Pair your **Bluetooth speaker** in Windows 11 Settings (or use laptop speakers) and set it as the Windows default output device.
2. Run the app:
   ```powershell
   cd C:\Users\0011TU\.gemini\antigravity\scratch\smart-buzz-wire-challenge
   .\.venv\Scripts\python.exe -m backend.app
   ```
3. Open your browser to `http://127.0.0.1:5000`.
4. Go to **Live Game**, click **Scan Ports** → **Connect USB** (or enable **Simulated Hardware Mode** to test without the Arduino connected).
