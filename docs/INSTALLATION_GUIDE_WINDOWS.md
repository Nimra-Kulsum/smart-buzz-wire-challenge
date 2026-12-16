# Windows 11 Software Installation Guide (Beginner Step-by-Step)

This guide explains how to set up and run the **Data-Driven Buzz Wire Game** on your Windows 11 laptop (`Intel i5-1335U`, ~`8 GB RAM`).

---

## 1. Where Your Project Folder Lives

Your complete project is stored in:
`C:\Users\0011TU\.gemini\antigravity\scratch\smart-buzz-wire-challenge`

To open it in **File Explorer**:
1. Press `Win + E` on your keyboard.
2. Click the address bar at the top, paste `C:\Users\0011TU\.gemini\antigravity\scratch\smart-buzz-wire-challenge`, and press `Enter`.

---

## 2. Installed Python Virtual Environment (`.venv`)

Your virtual environment `.venv` is **already created** with Python `3.12.10` and all required packages (`Flask`, `pyserial`, `pygame`, `pytest`, `python-dotenv`).

If you ever move to a fresh Windows 11 PC, run these commands in **PowerShell**:

```powershell
# 1. Open the project folder
cd C:\Users\0011TU\.gemini\antigravity\scratch\smart-buzz-wire-challenge

# 2. Create a Python virtual environment
python -m venv .venv

# 3. Install required Python libraries
.\.venv\Scripts\pip.exe install -r requirements.txt
```

---

## 3. How to Start the Local Application

1. Press the **Windows Key**, type `PowerShell`, and press **Enter**.
2. Copy and paste these two lines into PowerShell and press **Enter**:

```powershell
cd C:\Users\0011TU\.gemini\antigravity\scratch\smart-buzz-wire-challenge
.\.venv\Scripts\python.exe -m backend.app
```

3. You will see:
   `Smart Buzz Wire Dashboard starting at http://127.0.0.1:5000`
4. Keep that PowerShell window open, open **Microsoft Edge** or **Google Chrome**, and go to:
   **`http://127.0.0.1:5000`**
5. When you are done using the app, press `Ctrl + C` inside PowerShell to stop the server cleanly.

*(Shortcut: You can also run `.\scripts\run_server.ps1` inside the project folder.)*

---

## 4. How to Connect a Bluetooth Speaker for Audio

1. On Windows 11, open **Settings → Bluetooth & devices → Add device** and pair your Bluetooth speaker.
2. Click the **Speaker icon** on the bottom-right Windows taskbar → select your Bluetooth speaker as the output device.
3. In the dashboard, go to **Live Game** → **Laptop Audio & Volume** → click **Test Start** or **Test Mistake** to hear the sound through your Bluetooth speaker immediately.

---

## 5. Installing Arduino IDE (Only Needed When Uploading to Physical Arduino Uno)

1. Download **Arduino IDE 2.x** for Windows 11 from `https://www.arduino.cc/en/software` and install it.
2. Plug your Arduino Uno into a USB port on your laptop.
3. Follow [docs/hardware/ARDUINO_UNO_LAPTOP_GUIDE.md](hardware/ARDUINO_UNO_LAPTOP_GUIDE.md) to upload `firmware/buzz_wire_uno/buzz_wire_uno.ino`.
4. **Important:** Close the Arduino IDE Serial Monitor before clicking **Connect USB** in the Python dashboard.
