"""
Generate updated high-resolution diagrams for the actual implemented
Data-Driven Buzz Wire Game (Arduino Uno + USB Serial + Windows 11 Laptop):
1. docs/diagrams/arduino_software_architecture.png
2. docs/diagrams/arduino_hardware_connection.png
"""

import os
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_DIR = os.path.join(ROOT_DIR, "docs", "diagrams")
os.makedirs(OUT_DIR, exist_ok=True)
plt.rcParams["font.family"] = "DejaVu Sans"


def draw_software_architecture():
    fig, ax = plt.subplots(figsize=(11.5, 6.2), facecolor="#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis("off")

    ax.text(50, 59, "Software Architecture — Data-Driven Buzz Wire Game (Local + Public Demo)",
            ha="center", va="center", fontsize=12.2, fontweight="bold", color="#0F294A")

    # Left Box: Local Windows 11 Laptop Application
    ax.add_patch(FancyBboxPatch((2, 4), 61, 51, boxstyle="round,pad=0.4,rounding_size=1.4",
                                facecolor="#F4F7FC", edgecolor="#2563EB", lw=2))
    ax.text(32.5, 52.8, "LOCAL WINDOWS 11 APPLICATION (backend/app.py — Port 5000)",
            ha="center", va="center", fontsize=9.5, fontweight="bold", color="#1E40AF")

    boxes_left = [
        (17.5, 43.5, 21, 6.8, "ArduinoSerialService", "pyserial USB Listener (115200)\nCOM Auto-Detect & Reconnect", "#06B6D4"),
        (40.5, 43.5, 21, 6.8, "AudioService (pygame)", "start / mistake / victory WAV\nLaptop or Bluetooth Speaker", "#7C3AED"),
        (20.0, 31.5, 26, 8.5, "GameEngine State Machine", "IDLE / PLAYING / PAUSED / FINISHED\nTimer, Debounce, Simulator", "#2563EB"),
        (20.0, 19.5, 26, 8.5, "Analytics & CSV Service", "KPIs, Leaderboard, Zone Stats\nFormula-Safe CSV Export", "#059669"),
        (4.0,  7.0,  26, 8.0, "SQLite (buzz_wire.db)", "players, games, mistake_events\nzones, app_settings (WAL)", "#0F294A"),
        (35.0, 7.0,  26, 8.0, "Light Analytics Dashboard", "8 Responsive Pages + Chart.js\nOverview, Live, Players, Reports", "#0284C7"),
    ]
    for bx, by, bw, bh, title, sub, col in boxes_left:
        ax.add_patch(FancyBboxPatch((bx, by), bw, bh, boxstyle="round,pad=0.25,rounding_size=0.8",
                                    facecolor="#FFFFFF", edgecolor=col, lw=1.8))
        ax.text(bx + bw / 2, by + bh * 0.66, title, ha="center", va="center",
                fontsize=8.4, fontweight="bold", color=col)
        ax.text(bx + bw / 2, by + bh * 0.28, sub, ha="center", va="center",
                fontsize=7.2, color="#475569")

    # Arrows inside local app
    ax.annotate("", xy=(28, 40.3), xytext=(28, 43.3), arrowprops=dict(arrowstyle="->", color="#06B6D4", lw=1.8))
    ax.annotate("", xy=(51, 43.3), xytext=(42, 40.3), arrowprops=dict(arrowstyle="->", color="#7C3AED", lw=1.8))
    ax.annotate("", xy=(17, 15.3), xytext=(25, 31.3), arrowprops=dict(arrowstyle="<->", color="#0F294A", lw=1.6))
    ax.annotate("", xy=(33, 15.3), xytext=(33, 19.3), arrowprops=dict(arrowstyle="<->", color="#059669", lw=1.6))
    ax.annotate("", xy=(48, 15.3), xytext=(41, 31.3), arrowprops=dict(arrowstyle="<->", color="#0284C7", lw=1.6))

    # Leftmost Hardware Badge
    ax.add_patch(FancyBboxPatch((3.5, 36.5), 11.5, 13.5, boxstyle="round,pad=0.25,rounding_size=0.8",
                                facecolor="#FFFFFF", edgecolor="#F59E0B", lw=1.8))
    ax.text(9.25, 46.5, "Arduino Uno", ha="center", va="center", fontsize=8.4, fontweight="bold", color="#B45309")
    ax.text(9.25, 41.0, "USB Cable\n(Pending\nPhysical Test)", ha="center", va="center", fontsize=7.1, color="#475569")
    ax.annotate("", xy=(17.3, 46.8), xytext=(15.2, 46.8), arrowprops=dict(arrowstyle="<->", color="#F59E0B", lw=2))

    # Right Box: Isolated Public Demo Application
    ax.add_patch(FancyBboxPatch((66, 4), 32, 51, boxstyle="round,pad=0.4,rounding_size=1.4",
                                facecolor="#F5F3FF", edgecolor="#7C3AED", lw=2, linestyle="--"))
    ax.text(82, 52.8, "ISOLATED PUBLIC DEMO (public_demo/)",
            ha="center", va="center", fontsize=8.4, fontweight="bold", color="#5B21B6")

    demo_boxes = [
        (39, "Read-Only Flask App", "public_demo/app.py + wsgi.py\nZero COM Ports / Zero Local DB", "#7C3AED"),
        (26, "Sample Dataset Engine", "public_demo/demo_data.py\n6 Demo Players, 15 Sample Runs", "#059669"),
        (13, "Browser Interactive Demo", "Client-Side Simulator + Web Audio\nWorks When Laptop Is Off", "#0284C7"),
    ]
    for by, title, sub, col in demo_boxes:
        ax.add_patch(FancyBboxPatch((68.5, by), 27, 9.2, boxstyle="round,pad=0.25,rounding_size=0.8",
                                    facecolor="#FFFFFF", edgecolor=col, lw=1.8))
        ax.text(82, by + 6.2, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color=col)
        ax.text(82, by + 2.7, sub, ha="center", va="center", fontsize=7.4, color="#475569")

    ax.text(82, 7.5, "Cloud Ready: Render / PythonAnywhere\n(Not Yet Deployed Online)",
            ha="center", va="center", fontsize=7.8, fontweight="bold", color="#5B21B6")

    fig.savefig(os.path.join(OUT_DIR, "arduino_software_architecture.png"), dpi=240, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)


def draw_hardware_connection():
    fig, ax = plt.subplots(figsize=(11.5, 5.6), facecolor="#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 56)
    ax.axis("off")

    ax.text(50, 53, "Hardware-Software Connection Diagram (Proposed Arduino Uno + Laptop Setup)",
            ha="center", va="center", fontsize=12, fontweight="bold", color="#0F294A")

    # Track Zones (Left)
    ax.add_patch(FancyBboxPatch((3, 14), 27, 33, boxstyle="round,pad=0.3,rounding_size=1.0",
                                facecolor="#F8FAFC", edgecolor="#0F294A", lw=1.8))
    ax.text(16.5, 44.5, "Physical Buzz Wire Track", ha="center", va="center",
            fontsize=9.2, fontweight="bold", color="#0F294A")

    track_items = [
        (38.5, "Zone 1: Easy Curve", "#10B981"),
        (33.0, "Zone 2: Sharp Corner", "#F59E0B"),
        (27.5, "Zone 3: Narrow Zig-Zag", "#F97316"),
        (22.0, "Zone 4: Final Challenge", "#EF4444"),
        (16.5, "Dedicated Finish Pad", "#2563EB"),
    ]
    for ty, tlbl, tcol in track_items:
        ax.add_patch(FancyBboxPatch((5.5, ty - 1.8), 22, 3.8, boxstyle="round,pad=0.1,rounding_size=0.5",
                                    facecolor="#FFFFFF", edgecolor=tcol, lw=1.6))
        ax.text(16.5, ty + 0.1, tlbl, ha="center", va="center", fontsize=8.0, fontweight="bold", color=tcol)

    # Handheld Metal Loop
    ax.add_patch(FancyBboxPatch((3, 3.5), 27, 7.5, boxstyle="round,pad=0.2,rounding_size=0.8",
                                facecolor="#EFF6FF", edgecolor="#2563EB", lw=1.6))
    ax.text(16.5, 7.2, "Handheld Metal Loop Wand\n(Wired to Arduino GND)",
            ha="center", va="center", fontsize=8.2, fontweight="bold", color="#1E40AF")

    # Arduino Uno (Center)
    ax.add_patch(FancyBboxPatch((37, 10), 26, 37, boxstyle="round,pad=0.3,rounding_size=1.2",
                                facecolor="#F0FDFA", edgecolor="#06B6D4", lw=2.2))
    ax.text(50, 44.5, "ARDUINO UNO (Proposed Pins)", ha="center", va="center",
            fontsize=8.6, fontweight="bold", color="#0E7490")
    ax.text(50, 41.8, "INPUT_PULLUP (5V Safe Logic)", ha="center", va="center",
            fontsize=7.6, color="#0F766E")

    pin_rows = [
        (38.5, "D2  <- Zone 1", "#10B981"),
        (33.0, "D3  <- Zone 2", "#F59E0B"),
        (27.5, "D4  <- Zone 3", "#F97316"),
        (22.0, "D5  <- Zone 4 (Optional for 3Z)", "#EF4444"),
        (16.5, "D6  <- Finish Pad", "#2563EB"),
        (12.2, "D7/D8/D9 <- Opt. Buttons | GND <- Loop", "#475569"),
    ]
    for py, plbl, pcol in pin_rows:
        ax.text(39, py, plbl, ha="left", va="center", fontsize=7.8, fontweight="bold", color=pcol)

    for py in (38.5, 33.0, 27.5, 22.0, 16.5):
        ax.annotate("", xy=(36.8, py), xytext=(30.2, py),
                    arrowprops=dict(arrowstyle="->", color="#334155", lw=1.6))

    ax.annotate("", xy=(36.8, 12.2), xytext=(30.2, 7.2),
                arrowprops=dict(arrowstyle="->", color="#2563EB", lw=1.8))

    # Windows 11 Laptop (Right)
    ax.add_patch(FancyBboxPatch((71, 18), 26, 29, boxstyle="round,pad=0.3,rounding_size=1.2",
                                facecolor="#F8FAFC", edgecolor="#0F294A", lw=2))
    ax.text(84, 44.2, "Windows 11 Laptop", ha="center", va="center",
            fontsize=9.8, fontweight="bold", color="#0F294A")
    ax.text(84, 41.2, "(Intel i5-1335U • 8GB RAM)", ha="center", va="center",
            fontsize=7.5, color="#64748B")
    ax.text(84, 30.5, "• Python Flask Server\n• pyserial COM Listener\n• SQLite Database\n• Web Dashboard UI\n• pygame Audio Engine",
            ha="center", va="center", fontsize=8.1, color="#1E293B")

    # USB Arrow
    ax.annotate("", xy=(70.8, 32.5), xytext=(63.2, 32.5),
                arrowprops=dict(arrowstyle="<->", color="#2563EB", lw=2.5))
    ax.text(67, 36.2, "USB\n115200", ha="center", va="center", fontsize=8, fontweight="bold", color="#2563EB")

    # Bluetooth / Laptop Speakers (Bottom Right)
    ax.add_patch(FancyBboxPatch((71, 3.5), 26, 10, boxstyle="round,pad=0.2,rounding_size=0.8",
                                facecolor="#F5F3FF", edgecolor="#7C3AED", lw=1.8))
    ax.text(84, 8.5, "Laptop / Bluetooth Speaker\n(Start, Mistake, Victory Audio)",
            ha="center", va="center", fontsize=8.0, fontweight="bold", color="#5B21B6")
    ax.annotate("", xy=(84, 13.7), xytext=(84, 17.8),
                arrowprops=dict(arrowstyle="->", color="#7C3AED", lw=2))

    fig.savefig(os.path.join(OUT_DIR, "arduino_hardware_connection.png"), dpi=240, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)


if __name__ == "__main__":
    draw_software_architecture()
    draw_hardware_connection()
    print("Generated Arduino diagrams in:", OUT_DIR)
