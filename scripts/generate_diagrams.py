"""
Generate clean, high-resolution conceptual diagrams and illustrations
for the Smart Buzz Wire Challenge System proposal (.docx) and presentation (.pptx).

Outputs both light-background diagrams (for academic Word printing)
and dark-navy exhibition diagrams (for the PowerPoint presentation).
"""

import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
from matplotlib.path import Path

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_LIGHT = os.path.join(ROOT_DIR, "docs", "diagrams", "light")
OUT_DARK = os.path.join(ROOT_DIR, "docs", "diagrams", "dark")

os.makedirs(OUT_LIGHT, exist_ok=True)
os.makedirs(OUT_DARK, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"


def _save(fig, path):
    fig.savefig(path, dpi=240, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


# -------------------------------------------------------------------------
# 1. PHYSICAL BOARD & 4-ZONE TRACK LAYOUT (Light & Dark variants)
# -------------------------------------------------------------------------
def draw_physical_board(theme="light"):
    is_dark = theme == "dark"
    bg = "#071124" if is_dark else "#FFFFFF"
    board_fill = "#0F1E38" if is_dark else "#F8FAFC"
    board_edge = "#38BDF8" if is_dark else "#1E3A5F"
    text_main = "#F8FAFC" if is_dark else "#0F172A"
    text_sub = "#94A3B8" if is_dark else "#475569"

    fig, ax = plt.subplots(figsize=(11, 5.8), facecolor=bg)
    ax.set_facecolor(bg)
    ax.set_xlim(0, 120)
    ax.set_ylim(0, 68)
    ax.axis("off")

    # Dimension arrows (Fixed 120 cm x 60 cm board)
    ax.annotate("", xy=(5, 63), xytext=(115, 63),
                arrowprops=dict(arrowstyle="<->", color=board_edge, lw=1.6))
    ax.text(60, 65.2, "Fixed Board Length: 120 cm (Track Layout Proposed)",
            ha="center", va="center", fontsize=10.5, fontweight="bold", color=text_main)

    ax.annotate("", xy=(2.2, 5), xytext=(2.2, 59),
                arrowprops=dict(arrowstyle="<->", color=board_edge, lw=1.6))
    ax.text(0.8, 32, "60 cm\n(Fixed)", ha="center", va="center",
            rotation=90, fontsize=9.5, fontweight="bold", color=text_main)

    # Main baseboard
    board = FancyBboxPatch((5, 5), 110, 54, boxstyle="round,pad=0.6,rounding_size=2",
                           facecolor=board_fill, edgecolor=board_edge, linewidth=2.2)
    ax.add_patch(board)

    # Top Control Console Strip (LCD, LEDs, Speaker, Buttons)
    console = FancyBboxPatch((8, 46), 104, 10.5, boxstyle="round,pad=0.3,rounding_size=1.2",
                             facecolor="#162A4C" if is_dark else "#E2E8F0",
                             edgecolor="#2563EB" if is_dark else "#64748B", linewidth=1.4)
    ax.add_patch(console)
    ax.text(10, 54.6, "OPERATOR CONSOLE & ENCLOSURE", fontsize=8.5, fontweight="bold",
            color="#38BDF8" if is_dark else "#0F294A")

    # 16x2 LCD
    lcd = FancyBboxPatch((10, 47.2), 26, 6.2, boxstyle="round,pad=0.2,rounding_size=0.5",
                         facecolor="#064E3B", edgecolor="#10B981", linewidth=1.5)
    ax.add_patch(lcd)
    ax.text(23, 51.3, "ZONE 1: EASY CURVE", ha="center", va="center",
            fontsize=8, fontweight="bold", color="#6EE7B7", family="monospace")
    ax.text(23, 48.8, "TIME: 14.2s  ERR: 0", ha="center", va="center",
            fontsize=7.5, color="#A7F3D0", family="monospace")
    ax.text(23, 44.5, "16x2 I2C LCD", ha="center", va="center", fontsize=8, color=text_sub)

    # LEDs (Green, Yellow, Red)
    led_specs = [(41.5, "#22C55E", "GREEN\n(Victory)"),
                 (51.5, "#FACC15", "YELLOW\n(Warning)"),
                 (61.5, "#EF4444", "RED\n(Mistake)")]
    for lx, col, lbl in led_specs:
        ax.add_patch(Circle((lx, 50.8), 1.6, facecolor=col, edgecolor="#FFFFFF" if is_dark else "#1E293B", lw=1.2))
        ax.text(lx, 47.6, lbl, ha="center", va="top", fontsize=7.0, color=text_main)

    # Start & Reset buttons
    ax.add_patch(FancyBboxPatch((70, 48.2), 11.5, 4.4, boxstyle="round,pad=0.2,rounding_size=0.6",
                                facecolor="#16A34A", edgecolor="#DCFCE7", lw=1.2))
    ax.text(75.75, 50.4, "START", ha="center", va="center", fontsize=8.5, fontweight="bold", color="#FFFFFF")

    ax.add_patch(FancyBboxPatch((83.5, 48.2), 11.5, 4.4, boxstyle="round,pad=0.2,rounding_size=0.6",
                                facecolor="#DC2626", edgecolor="#FEE2E2", lw=1.2))
    ax.text(89.25, 50.4, "RESET", ha="center", va="center", fontsize=8.5, fontweight="bold", color="#FFFFFF")

    # 3W Speaker Grille
    spk = FancyBboxPatch((98, 47.2), 11.5, 6.2, boxstyle="round,pad=0.2,rounding_size=0.6",
                         facecolor="#1E293B", edgecolor="#38BDF8" if is_dark else "#475569", lw=1.2)
    ax.add_patch(spk)
    for sx in np.linspace(100, 107.5, 4):
        for sy in np.linspace(48.6, 52.0, 3):
            ax.add_patch(Circle((sx, sy), 0.35, facecolor="#94A3B8"))
    ax.text(103.8, 44.5, "3W Speaker", ha="center", va="center", fontsize=8, color=text_sub)

    # Track Start Post and Finish Pad
    ax.add_patch(FancyBboxPatch((9.5, 21), 7.5, 10, boxstyle="round,pad=0.2,rounding_size=0.8",
                                facecolor="#059669", edgecolor="#A7F3D0", lw=1.5))
    ax.text(13.25, 26, "START\nZONE", ha="center", va="center", fontsize=8.5, fontweight="bold", color="#FFFFFF")

    ax.add_patch(FancyBboxPatch((102.5, 21), 9.0, 10, boxstyle="round,pad=0.2,rounding_size=0.8",
                                facecolor="#0284C7", edgecolor="#BAE6FD", lw=1.5))
    ax.text(107.0, 26, "FINISH\nPAD\n(GPIO 27)", ha="center", va="center", fontsize=7.8, fontweight="bold", color="#FFFFFF")

    # 4 Electrically Isolated Wire Zones
    # Zone 1: Easy Curve (x: 17 to 36)
    z1_x = np.linspace(17.5, 35.5, 60)
    z1_y = 26 + 6.5 * np.sin((z1_x - 17.5) / 18.0 * np.pi)
    ax.plot(z1_x, z1_y, color="#22C55E", lw=5.5, solid_capstyle="round")

    # Zone 2: Sharp Corner (x: 37.5 to 57.5)
    z2_x = [37.5, 42.5, 47.5, 52.5, 57.5]
    z2_y = [26, 35.5, 24, 35.5, 26]
    ax.plot(z2_x, z2_y, color="#FACC15", lw=5.5, solid_capstyle="round", solid_joinstyle="miter")

    # Zone 3: Narrow Zig-Zag (x: 59.5 to 80.5)
    z3_x = [59.5, 62.5, 65.5, 68.5, 71.5, 74.5, 77.5, 80.5]
    z3_y = [26, 35, 21, 35, 21, 35, 21, 26]
    ax.plot(z3_x, z3_y, color="#FB923C", lw=5.5, solid_capstyle="round", solid_joinstyle="miter")

    # Zone 4: Final Challenge (x: 82.5 to 101.5)
    z4_x = np.linspace(82.5, 101.5, 80)
    z4_y = 26 + 7.5 * np.sin((z4_x - 82.5) * 0.65)
    ax.plot(z4_x, z4_y, color="#EF4444", lw=5.5, solid_capstyle="round")

    # Insulating Spacers between zones (non-conductive gaps)
    gap_xs = [36.5, 58.5, 81.5, 102.0]
    for gx in gap_xs:
        ax.add_patch(FancyBboxPatch((gx - 0.8, 23.5), 1.6, 5.0, boxstyle="round,pad=0.1",
                                    facecolor="#475569", edgecolor="#FFFFFF", lw=1.0, zorder=5))
    ax.text(74.5, 14.8, "Insulated Air-Gap / Nylon Couplers (No Continuity Between Zones)",
            ha="center", va="center", fontsize=7.8, style="italic", color="#38BDF8" if is_dark else "#0F294A")

    # Zone Labels
    zones = [
        (26.5, 39.0, "ZONE 1\nEasy Curve\n(GPIO 32)", "#22C55E"),
        (47.5, 40.5, "ZONE 2\nSharp Corner\n(GPIO 33)", "#FACC15" if is_dark else "#CA8A04"),
        (70.0, 40.5, "ZONE 3\nNarrow Zig-Zag\n(GPIO 25)", "#FB923C" if is_dark else "#EA580C"),
        (92.0, 39.0, "ZONE 4\nFinal Challenge\n(GPIO 26)", "#EF4444"),
    ]
    for zx, zy, ztxt, zcol in zones:
        ax.text(zx, zy, ztxt, ha="center", va="center", fontsize=8.3, fontweight="bold", color=zcol)

    # Handheld Metal Loop Wand Illustration (at Zone 1-2 area, cleanly separated)
    loop = Circle((29.5, 29.5), 2.1, facecolor="none", edgecolor="#38BDF8" if is_dark else "#0284C7", lw=2.8, zorder=6)
    ax.add_patch(loop)
    ax.plot([29.5, 29.5], [27.4, 21.0], color="#38BDF8" if is_dark else "#0284C7", lw=2.8, zorder=6)
    ax.add_patch(FancyBboxPatch((28.0, 14.2), 3.0, 6.8, boxstyle="round,pad=0.2,rounding_size=0.8",
                                facecolor="#334155", edgecolor="#94A3B8", lw=1.4, zorder=6))
    ax.text(26.8, 17.5, "Metal Loop + Grip\n(Common GND)", ha="right", va="center",
            fontsize=8.0, fontweight="bold", color=text_main)

    # Player Position Note & ESP32 Enclosure Note (Bottom row cleanly separated)
    ax.text(10, 8.8, "Internal Electronics Bay (Beneath Board): ESP32 DevKit V1 + DFPlayer + 5V Supply",
            ha="left", va="center", fontsize=7.8, color=text_sub,
            bbox=dict(boxstyle="round,pad=0.4", facecolor=bg, edgecolor=board_edge, lw=1.0))

    ax.text(92, 8.8, "PLAYER STANDING SIDE (Front)", ha="center", va="center",
            fontsize=8.8, fontweight="bold", color="#38BDF8" if is_dark else "#1D4ED8")

    _save(fig, os.path.join(OUT_DARK if is_dark else OUT_LIGHT, "physical_board_design.png"))


# -------------------------------------------------------------------------
# 2. FOUR-ZONE ELECTRICAL ISOLATION & DETECTION SCHEMATIC
# -------------------------------------------------------------------------
def draw_zone_isolation(theme="light"):
    is_dark = theme == "dark"
    bg = "#071124" if is_dark else "#FFFFFF"
    card = "#0F1E38" if is_dark else "#F8FAFC"
    text_main = "#F8FAFC" if is_dark else "#0F172A"
    text_sub = "#94A3B8" if is_dark else "#475569"

    fig, ax = plt.subplots(figsize=(11, 5.2), facecolor=bg)
    ax.set_facecolor(bg)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 56)
    ax.axis("off")

    ax.text(50, 54.5, "Four-Zone Electrical Isolation & Low-Voltage (3.3V) Contact Sensing",
            ha="center", va="center", fontsize=12, fontweight="bold", color=text_main)

    # ESP32 Box on bottom
    esp = FancyBboxPatch((12, 3), 76, 14.5, boxstyle="round,pad=0.4,rounding_size=1.2",
                         facecolor=card, edgecolor="#38BDF8" if is_dark else "#0F294A", lw=2)
    ax.add_patch(esp)
    ax.text(50, 14.5, "ESP32 DevKit V1 (3.3V Logic — Internal INPUT_PULLUP Enabled)",
            ha="center", va="center", fontsize=9.8, fontweight="bold", color="#38BDF8" if is_dark else "#0F294A",
            bbox=dict(boxstyle="round,pad=0.2", facecolor=card, edgecolor="none"), zorder=4)

    pins = [
        (20, "GPIO 32", "Zone 1", "#22C55E"),
        (35, "GPIO 33", "Zone 2", "#FACC15" if is_dark else "#CA8A04"),
        (50, "GPIO 25", "Zone 3", "#FB923C" if is_dark else "#EA580C"),
        (65, "GPIO 26", "Zone 4", "#EF4444"),
        (80, "GPIO 27", "Finish Pad", "#0284C7"),
    ]

    for px, pin_name, zlabel, col in pins:
        # Pin badge on ESP32
        ax.add_patch(FancyBboxPatch((px - 5.5, 5.2), 11, 4.5, boxstyle="round,pad=0.2",
                                    facecolor=col, edgecolor="#FFFFFF" if is_dark else "#0F172A", lw=1, zorder=5))
        ax.text(px, 7.45, pin_name, ha="center", va="center", fontsize=8.5, fontweight="bold",
                color="#0F172A" if col == "#FACC15" else "#FFFFFF", zorder=6)

        # Wire up to isolated track segment
        ax.plot([px, px], [9.8, 30], color=col, lw=2.2, zorder=2)

        # Pull-up indicator badge
        ax.text(px + 1.0, 21.5, "3.3V\nHIGH", fontsize=7.2, color=text_sub)

        # Isolated conductive segment
        ax.plot([px - 5.5, px + 5.5], [30, 30], color=col, lw=6.5, solid_capstyle="butt")
        ax.text(px, 33.2, zlabel, ha="center", va="center", fontsize=9, fontweight="bold", color=col)

    # Insulating gaps
    for gx in [27.5, 42.5, 57.5, 72.5]:
        ax.add_patch(FancyBboxPatch((gx - 1.3, 28.2), 2.6, 3.6, boxstyle="round,pad=0.1",
                                    facecolor="#475569", edgecolor="#CBD5E1", lw=1))
        ax.text(gx, 25.8, "Insulator\nGap", ha="center", va="center", fontsize=7, color=text_sub)

    # Common GND Loop touching Zone 2
    ax.add_patch(Circle((35, 30), 2.2, facecolor="none", edgecolor="#38BDF8" if is_dark else "#1D4ED8", lw=2.8, zorder=6))
    ax.plot([35, 35], [32.2, 46.5], color="#38BDF8" if is_dark else "#1D4ED8", lw=2.6)
    ax.plot([35, 92], [46.5, 46.5], color="#38BDF8" if is_dark else "#1D4ED8", lw=2.6)
    ax.plot([92, 92], [46.5, 10.5], color="#38BDF8" if is_dark else "#1D4ED8", lw=2.6)
    ax.plot([92, 88], [10.5, 10.5], color="#38BDF8" if is_dark else "#1D4ED8", lw=2.6)

    ax.text(63.5, 49.0, "Handheld Metal Loop (Connected to Common ESP32 GND)",
            ha="center", va="center", fontsize=9.2, fontweight="bold",
            color="#38BDF8" if is_dark else "#1D4ED8")
    ax.text(35, 41.2, "Contact pulls ONLY\nGPIO 33 LOW (0V)", ha="center", va="center",
            fontsize=8.2, fontweight="bold", color="#FACC15" if is_dark else "#B45309",
            bbox=dict(boxstyle="round,pad=0.35", facecolor=card, edgecolor="#FACC15" if is_dark else "#CA8A04"), zorder=7)

    _save(fig, os.path.join(OUT_DARK if is_dark else OUT_LIGHT, "zone_isolation_schematic.png"))


# -------------------------------------------------------------------------
# 3. SYSTEM ARCHITECTURE DIAGRAM (9-Layer End-to-End Flow)
# -------------------------------------------------------------------------
def draw_system_architecture(theme="light"):
    is_dark = theme == "dark"
    bg = "#071124" if is_dark else "#FFFFFF"
    box_bg = "#0F1E38" if is_dark else "#F8FAFC"
    text_main = "#F8FAFC" if is_dark else "#0F172A"
    text_sub = "#CBD5E1" if is_dark else "#475569"

    fig, ax = plt.subplots(figsize=(11, 5.8), facecolor=bg)
    ax.set_facecolor(bg)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 62)
    ax.axis("off")

    ax.text(50, 59, "System Architecture — Edge-First IoT & Web Analytics Pipeline",
            ha="center", va="center", fontsize=12, fontweight="bold", color=text_main)

    # Left Column: Edge Hardware Layer (Offline-Resilient)
    edge_frame = FancyBboxPatch((2, 5), 39, 50, boxstyle="round,pad=0.5,rounding_size=1.5",
                                facecolor="#0B1830" if is_dark else "#EFF6FF",
                                edgecolor="#38BDF8" if is_dark else "#1D4ED8", lw=2, linestyle="--")
    ax.add_patch(edge_frame)
    ax.text(21.5, 52.8, "LOCAL HARDWARE LAYER (Works Offline)",
            ha="center", va="center", fontsize=9.2, fontweight="bold",
            color="#38BDF8" if is_dark else "#1D4ED8")

    left_boxes = [
        (43, "1. Physical Track & Metal Loop", "4 Isolated Wire Zones + Finish Pad (GND Loop)", "#22C55E"),
        (33, "2. Zone & Finish Sensors", "GPIOs 32, 33, 25, 26, 27 + Start/Reset (14, 13)", "#FACC15" if is_dark else "#CA8A04"),
        (22, "3. ESP32 DevKit V1 Controller", "State Machine, Debounce, Timer, First-Touch Logic", "#38BDF8" if is_dark else "#0284C7"),
        (10, "4. Local Feedback Peripherals", "16x2 I2C LCD + R/Y/G LEDs + DFPlayer + 3W Speaker", "#A855F7"),
    ]
    for by, title, sub, col in left_boxes:
        b = FancyBboxPatch((4.5, by - 2.5), 34, 7.2, boxstyle="round,pad=0.3,rounding_size=0.8",
                           facecolor=box_bg, edgecolor=col, lw=1.8)
        ax.add_patch(b)
        ax.text(21.5, by + 2.2, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color=col)
        ax.text(21.5, by - 0.6, sub, ha="center", va="center", fontsize=7.3, color=text_sub)

    for y_top, y_bot in [(40.5, 37.7), (30.5, 26.7), (19.5, 14.7)]:
        ax.annotate("", xy=(21.5, y_bot), xytext=(21.5, y_top),
                    arrowprops=dict(arrowstyle="->", color="#38BDF8" if is_dark else "#1E3A5F", lw=2))

    # Wi-Fi Bridge Arrow (wide clean center gap between x=41 and x=57)
    ax.annotate("", xy=(58.5, 24), xytext=(39.0, 22.5),
                arrowprops=dict(arrowstyle="->", color="#22C55E", lw=2.8))
    ax.text(49.0, 27.8, "Wi-Fi\nHTTP/JSON", ha="center", va="center", fontsize=8.5,
            fontweight="bold", color="#22C55E")

    # Right Column: Software & Analytics Layer
    sw_frame = FancyBboxPatch((57, 5), 41, 50, boxstyle="round,pad=0.5,rounding_size=1.5",
                              facecolor="#0B1830" if is_dark else "#F0FDF4",
                              edgecolor="#22C55E" if is_dark else "#15803D", lw=2)
    ax.add_patch(sw_frame)
    ax.text(77.5, 52.8, "BACKEND & ANALYTICS LAYER (PC / Server)",
            ha="center", va="center", fontsize=9.2, fontweight="bold",
            color="#22C55E" if is_dark else "#15803D")

    right_boxes = [
        (43, "5. Flask REST API Server", "Input Validation, Heartbeat, Event Endpoints", "#38BDF8" if is_dark else "#0284C7"),
        (33, "6. SQLite Relational Database", "players, games, mistake_events, zone_stats", "#FACC15" if is_dark else "#CA8A04"),
        (22, "7. Web Arcade Dashboard", "HTML5 + CSS3 + JavaScript + Chart.js + Simulator", "#22C55E"),
        (10, "8. Analytics, Leaderboard & CSV", "Zone Difficulty, Success %, History, Export Reports", "#FB923C" if is_dark else "#EA580C"),
    ]
    for by, title, sub, col in right_boxes:
        b = FancyBboxPatch((59.5, by - 2.5), 36, 7.2, boxstyle="round,pad=0.3,rounding_size=0.8",
                           facecolor=box_bg, edgecolor=col, lw=1.8)
        ax.add_patch(b)
        ax.text(77.5, by + 2.2, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color=col)
        ax.text(77.5, by - 0.6, sub, ha="center", va="center", fontsize=7.3, color=text_sub)

    for y_top, y_bot in [(40.5, 37.7), (30.5, 26.7), (19.5, 14.7)]:
        ax.annotate("", xy=(77.5, y_bot), xytext=(77.5, y_top),
                    arrowprops=dict(arrowstyle="->", color="#22C55E" if is_dark else "#15803D", lw=2))

    _save(fig, os.path.join(OUT_DARK if is_dark else OUT_LIGHT, "system_architecture.png"))


# -------------------------------------------------------------------------
# 4. GAME STATE MACHINE DIAGRAM
# -------------------------------------------------------------------------
def draw_state_machine(theme="light"):
    is_dark = theme == "dark"
    bg = "#071124" if is_dark else "#FFFFFF"
    box_bg = "#0F1E38" if is_dark else "#F8FAFC"
    text_main = "#F8FAFC" if is_dark else "#0F172A"
    text_sub = "#CBD5E1" if is_dark else "#475569"

    fig, ax = plt.subplots(figsize=(11, 5.0), facecolor=bg)
    ax.set_facecolor(bg)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 50)
    ax.axis("off")

    ax.text(50, 47, "ESP32 Game State Machine Lifecycle",
            ha="center", va="center", fontsize=12, fontweight="bold", color=text_main)

    states = [
        (11, 31, "IDLE", "Attract Screen\nGreen Standby", "#64748B"),
        (33, 31, "READY", "Play 001.mp3\nInit Timer & API", "#38BDF8" if is_dark else "#0284C7"),
        (56, 31, "STARTED", "Poll Zones 1-4\n& Finish Pad", "#22C55E"),
        (56, 10, "MISTAKE\nDETECTED", "002.mp3 + Red LED\nPenalty Delay", "#EF4444"),
        (82, 31, "FINISHED", "003.mp3 + Green\nSave Final Record", "#10B981"),
        (82, 10, "RESET", "Clear Counters\nReturn to IDLE", "#FACC15" if is_dark else "#CA8A04"),
    ]

    for sx, sy, title, desc, col in states:
        box = FancyBboxPatch((sx - 8, sy - 5.5), 16, 11, boxstyle="round,pad=0.3,rounding_size=1.2",
                             facecolor=box_bg, edgecolor=col, lw=2.2)
        ax.add_patch(box)
        ax.text(sx, sy + 2.2, title, ha="center", va="center", fontsize=9.2, fontweight="bold", color=col)
        ax.text(sx, sy - 2.2, desc, ha="center", va="center", fontsize=7.6, color=text_sub)

    arrow_col = "#94A3B8" if is_dark else "#334155"
    # IDLE -> READY
    ax.annotate("", xy=(24.8, 31), xytext=(19.2, 31),
                arrowprops=dict(arrowstyle="->", color=arrow_col, lw=2))
    ax.text(22, 33.5, "START\nBtn", ha="center", va="center", fontsize=7.5, color=text_main)

    # READY -> STARTED
    ax.annotate("", xy=(47.8, 31), xytext=(41.2, 31),
                arrowprops=dict(arrowstyle="->", color=arrow_col, lw=2))
    ax.text(44.5, 33.5, "Chime\nDone", ha="center", va="center", fontsize=7.5, color=text_main)

    # STARTED -> FINISHED
    ax.annotate("", xy=(73.8, 31), xytext=(64.2, 31),
                arrowprops=dict(arrowstyle="->", color="#22C55E", lw=2.2))
    ax.text(69, 33.5, "Finish\nPad", ha="center", va="center", fontsize=7.5, fontweight="bold", color="#22C55E")

    # STARTED <-> MISTAKE_DETECTED
    ax.annotate("", xy=(53, 15.8), xytext=(53, 25.2),
                arrowprops=dict(arrowstyle="->", color="#EF4444", lw=2))
    ax.text(47.2, 20.5, "Zone 1-4\nTouch", ha="center", va="center", fontsize=7.5, color="#EF4444")

    ax.annotate("", xy=(59, 25.2), xytext=(59, 15.8),
                arrowprops=dict(arrowstyle="->", color="#22C55E", lw=2))
    ax.text(65.2, 20.5, "Continue\n(After Delay)", ha="center", va="center", fontsize=7.5, color="#22C55E")

    # FINISHED -> RESET
    ax.annotate("", xy=(82, 15.8), xytext=(82, 25.2),
                arrowprops=dict(arrowstyle="->", color=arrow_col, lw=2))
    ax.text(88.5, 20.5, "Next Player /\nRESET Btn", ha="center", va="center", fontsize=7.5, color=text_main)

    # RESET -> IDLE
    ax.plot([73.8, 11, 11], [10, 10, 25.2], color=arrow_col, lw=1.8, linestyle="--")
    ax.annotate("", xy=(11, 25.3), xytext=(11, 22),
                arrowprops=dict(arrowstyle="->", color=arrow_col, lw=2))
    ax.text(30, 11.8, "Auto Return to IDLE", ha="center", va="center", fontsize=7.8, color=text_sub)

    _save(fig, os.path.join(OUT_DARK if is_dark else OUT_LIGHT, "game_state_machine.png"))


# -------------------------------------------------------------------------
# 5. CONCEPTUAL ARCADE DASHBOARD MOCKUP
# -------------------------------------------------------------------------
def draw_dashboard_mockup(theme="dark"):
    is_dark = theme == "dark"
    bg = "#071124" if is_dark else "#F1F5F9"
    panel = "#0F1E38" if is_dark else "#FFFFFF"
    border = "#1E3A5F" if is_dark else "#CBD5E1"
    text_main = "#F8FAFC" if is_dark else "#0F172A"
    text_sub = "#94A3B8" if is_dark else "#475569"

    fig, ax = plt.subplots(figsize=(11, 5.8), facecolor=bg)
    ax.set_facecolor(bg)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 58)
    ax.axis("off")

    # Header bar
    ax.add_patch(FancyBboxPatch((2, 51), 96, 5.5, boxstyle="round,pad=0.2,rounding_size=0.8",
                                facecolor=panel, edgecolor="#00E5FF" if is_dark else "#0284C7", lw=1.6))
    ax.text(4, 53.7, "SMART BUZZ WIRE CHALLENGE — CONCEPTUAL ARCADE DASHBOARD",
            ha="left", va="center", fontsize=10, fontweight="bold", color="#00E5FF" if is_dark else "#0F294A")
    ax.add_patch(FancyBboxPatch((72, 52.2), 24, 3.0, boxstyle="round,pad=0.1,rounding_size=0.5",
                                facecolor="#064E3B", edgecolor="#22C55E", lw=1))
    ax.text(84, 53.7, "CONCEPTUAL UI MOCKUP", ha="center", va="center",
            fontsize=7.8, fontweight="bold", color="#6EE7B7")

    # KPI Cards Row
    kpis = [
        (2, "AVG COMPLETION TIME", "--.- s", "#38BDF8" if is_dark else "#0284C7"),
        (26.5, "SUCCESS RATE", "-- %", "#22C55E"),
        (51, "TOTAL MISTAKES", "---", "#EF4444"),
        (75.5, "HARDEST ZONE", "Zone 3 (Planned)", "#FACC15" if is_dark else "#CA8A04"),
    ]
    for kx, label, val, col in kpis:
        ax.add_patch(FancyBboxPatch((kx, 40), 22.5, 9, boxstyle="round,pad=0.2,rounding_size=0.8",
                                    facecolor=panel, edgecolor=col, lw=1.6))
        ax.text(kx + 1.5, 46.5, label, fontsize=7.5, fontweight="bold", color=text_sub)
        ax.text(kx + 1.5, 42.3, val, fontsize=13, fontweight="bold", color=col)

    # Left Card: Live Game Monitor
    ax.add_patch(FancyBboxPatch((2, 4), 46, 34, boxstyle="round,pad=0.3,rounding_size=1.0",
                                facecolor=panel, edgecolor=border, lw=1.5))
    ax.text(4, 35.5, "LIVE GAME MONITOR", fontsize=9.5, fontweight="bold",
            color="#00E5FF" if is_dark else "#0F294A")
    ax.text(4, 32.0, "Active State: STARTED  |  Player: [Visitor Placeholder]", fontsize=8.3, color=text_main)
    ax.text(4, 29.0, "Elapsed Timer: 00:18.4  |  Mistakes: 2", fontsize=8.3, color="#22C55E")

    # 4 Zone status pills inside Live Monitor
    z_pills = [
        (4, "Z1: Easy Curve", "#22C55E", "OK"),
        (15, "Z2: Sharp Corner", "#FACC15" if is_dark else "#CA8A04", "1 Hit"),
        (26, "Z3: Narrow ZigZag", "#EF4444", "1 Hit"),
        (37, "Z4: Final", "#64748B", "Next"),
    ]
    for zx, zt, zc, zs in z_pills:
        ax.add_patch(FancyBboxPatch((zx, 18), 9.8, 8.2, boxstyle="round,pad=0.15,rounding_size=0.6",
                                    facecolor=bg, edgecolor=zc, lw=1.4))
        ax.text(zx + 4.9, 23.8, zt.split(":")[0], ha="center", va="center", fontsize=8.5, fontweight="bold", color=zc)
        ax.text(zx + 4.9, 20.2, zs, ha="center", va="center", fontsize=7.5, color=text_main)

    ax.add_patch(FancyBboxPatch((4, 6.5), 42, 9.0, boxstyle="round,pad=0.2,rounding_size=0.6",
                                facecolor=bg, edgecolor=border, lw=1))
    ax.text(5.2, 13.0, "SIMULATION CONTROLS (Test Without Hardware)", fontsize=7.5,
            fontweight="bold", color="#38BDF8" if is_dark else "#0284C7")
    ax.text(5.2, 9.2, "[Start Demo]  [Zone 1-4 Hit]  [Finish Pad]  [Reset]",
            fontsize=7.9, color=text_main, family="monospace")

    # Right Card: Zone Mistake Distribution Chart (Conceptual Illustration)
    ax.add_patch(FancyBboxPatch((50, 4), 48, 34, boxstyle="round,pad=0.3,rounding_size=1.0",
                                facecolor=panel, edgecolor=border, lw=1.5))
    ax.text(52, 35.5, "ZONE MISTAKE ANALYTICS (Illustrative Layout)", fontsize=9.5,
            fontweight="bold", color="#00E5FF" if is_dark else "#0F294A")

    bars = [
        (55, 8, "Z1\nEasy", "#22C55E"),
        (66, 15, "Z2\nCorner", "#FACC15" if is_dark else "#CA8A04"),
        (77, 22, "Z3\nZigZag", "#FB923C" if is_dark else "#EA580C"),
        (88, 18, "Z4\nFinal", "#EF4444"),
    ]
    for bx, bh, bl, bc in bars:
        ax.add_patch(FancyBboxPatch((bx, 11), 6.5, bh, boxstyle="round,pad=0.1,rounding_size=0.4",
                                    facecolor=bc, edgecolor="none"))
        ax.text(bx + 3.25, 8.0, bl, ha="center", va="center", fontsize=7.8, color=text_main)
    ax.text(74, 5.2, "Note: Illustrative bars only — real app displays live SQLite records.",
            ha="center", va="center", fontsize=7.2, style="italic", color=text_sub)

    _save(fig, os.path.join(OUT_DARK if is_dark else OUT_LIGHT, "dashboard_mockup.png"))


# -------------------------------------------------------------------------
# 6. SIX-WEEK DEVELOPMENT TIMELINE GANTT CHART
# -------------------------------------------------------------------------
def draw_timeline_gantt(theme="light"):
    is_dark = theme == "dark"
    bg = "#071124" if is_dark else "#FFFFFF"
    text_main = "#F8FAFC" if is_dark else "#0F172A"
    grid_col = "#1E3A5F" if is_dark else "#E2E8F0"

    fig, ax = plt.subplots(figsize=(10.5, 4.2), facecolor=bg)
    ax.set_facecolor(bg)

    tasks = [
        ("Week 6: Integration, Testing & Final Polish", 5, 1, "#22C55E"),
        ("Week 5: Wi-Fi Telemetry & Board Construction", 4, 1, "#FB923C" if is_dark else "#EA580C"),
        ("Week 4: Dashboard UI, Charts & Simulation", 3, 1, "#38BDF8" if is_dark else "#0284C7"),
        ("Week 3: Flask REST API & SQLite Database", 2, 1, "#A855F7"),
        ("Week 2: ESP32 Firmware, LCD & DFPlayer Audio", 1, 1, "#FACC15" if is_dark else "#CA8A04"),
        ("Week 1: Design, Parts Procurement & Circuit Test", 0, 1, "#38BDF8" if is_dark else "#1D4ED8"),
    ]

    for idx, (label, start, dur, col) in enumerate(tasks):
        ax.barh(idx, dur, left=start, height=0.55, color=col, edgecolor="#FFFFFF" if is_dark else "#1E293B", lw=1)
        ax.text(start + 0.5, idx, f"W{start + 1}", ha="center", va="center",
                fontsize=8.5, fontweight="bold", color="#0F172A" if col == "#FACC15" else "#FFFFFF")

    ax.set_yticks(range(len(tasks)))
    ax.set_yticklabels([t[0] for t in tasks], fontsize=9, fontweight="bold", color=text_main)
    ax.set_xlim(0, 6)
    ax.set_xticks(range(7))
    ax.set_xticklabels([f"Start", "Wk 1", "Wk 2", "Wk 3", "Wk 4", "Wk 5", "Wk 6"],
                       fontsize=9, color=text_main)
    ax.grid(axis="x", linestyle="--", color=grid_col, alpha=0.8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(grid_col)
    ax.spines["bottom"].set_color(grid_col)
    ax.set_title("Proposed Six-Week Implementation Plan", fontsize=11.5, fontweight="bold", color=text_main, pad=12)

    _save(fig, os.path.join(OUT_DARK if is_dark else OUT_LIGHT, "timeline_gantt.png"))


# -------------------------------------------------------------------------
# 7. HARDWARE WIRING BLOCK DIAGRAM (Safe 3.3V / 5V Separation)
# -------------------------------------------------------------------------
def draw_wiring_block(theme="light"):
    is_dark = theme == "dark"
    bg = "#071124" if is_dark else "#FFFFFF"
    card = "#0F1E38" if is_dark else "#F8FAFC"
    text_main = "#F8FAFC" if is_dark else "#0F172A"
    text_sub = "#CBD5E1" if is_dark else "#475569"

    fig, ax = plt.subplots(figsize=(11, 5.4), facecolor=bg)
    ax.set_facecolor(bg)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 56)
    ax.axis("off")

    ax.text(50, 53, "Proposed Circuit Interconnect & 3.3V / 5V Safety Architecture",
            ha="center", va="center", fontsize=11.5, fontweight="bold", color=text_main)

    # Center ESP32 (Wide enough for zero text overlap)
    ax.add_patch(FancyBboxPatch((31, 14), 38, 28, boxstyle="round,pad=0.3,rounding_size=1.2",
                                facecolor=card, edgecolor="#38BDF8" if is_dark else "#0F294A", lw=2.2))
    ax.text(50, 39.2, "ESP32 DevKit V1", ha="center", va="center", fontsize=10.5, fontweight="bold",
            color="#38BDF8" if is_dark else "#0F294A")
    ax.text(50, 36.2, "(3.3V GPIO Logic Only)", ha="center", va="center", fontsize=8, color="#22C55E")

    left_pins = [
        (32, "G32: Zone 1"),
        (29, "G33: Zone 2"),
        (26, "G25: Zone 3"),
        (23, "G26: Zone 4"),
        (20, "G27: Finish Pad"),
        (17, "G14/13: START/RST"),
    ]
    for py, txt in left_pins:
        ax.text(32.5, py, txt, ha="left", va="center", fontsize=7.6, fontweight="bold", color=text_main)

    right_pins = [
        (32, "LCD I2C: G21/22"),
        (28, "DFPlayer: G16/17"),
        (24, "DF BUSY: G4"),
        (20, "Red LED: G23 (220R)"),
        (17, "Y/G LED: G19/18"),
    ]
    for py, txt in right_pins:
        ax.text(67.5, py, txt, ha="right", va="center", fontsize=7.6, fontweight="bold", color=text_main)

    # Left Side Blocks
    ax.add_patch(FancyBboxPatch((2, 24), 23, 16, boxstyle="round,pad=0.3,rounding_size=1",
                                facecolor=card, edgecolor="#22C55E", lw=1.8))
    ax.text(13.5, 37, "Track Zones 1-4 & Finish", ha="center", va="center", fontsize=8.8, fontweight="bold", color="#22C55E")
    ax.text(13.5, 31.2, "INPUT_PULLUP (3.3V)\nMetal Loop = Common GND\nInsulated Zone Gaps",
            ha="center", va="center", fontsize=7.5, color=text_sub)
    ax.annotate("", xy=(30.8, 28), xytext=(25.2, 31), arrowprops=dict(arrowstyle="<->", color="#22C55E", lw=1.8))

    ax.add_patch(FancyBboxPatch((2, 9), 23, 11, boxstyle="round,pad=0.3,rounding_size=1",
                                facecolor=card, edgecolor="#38BDF8" if is_dark else "#0284C7", lw=1.8))
    ax.text(13.5, 17, "START & RESET Buttons", ha="center", va="center", fontsize=8.8, fontweight="bold",
            color="#38BDF8" if is_dark else "#0284C7")
    ax.text(13.5, 12.5, "Momentary Switches to GND\nSoftware Debounce (50 ms)", ha="center", va="center", fontsize=7.5, color=text_sub)
    ax.annotate("", xy=(30.8, 17), xytext=(25.2, 15), arrowprops=dict(arrowstyle="->", color="#38BDF8" if is_dark else "#0284C7", lw=1.8))

    # Right Side Blocks
    ax.add_patch(FancyBboxPatch((75, 33), 23, 13, boxstyle="round,pad=0.3,rounding_size=1",
                                facecolor=card, edgecolor="#FACC15" if is_dark else "#CA8A04", lw=1.8))
    ax.text(86.5, 43, "16x2 I2C LCD (5V)", ha="center", va="center", fontsize=8.8, fontweight="bold",
            color="#FACC15" if is_dark else "#CA8A04")
    ax.text(86.5, 37.5, "Via 3.3V <-> 5V BSS138\nBidirectional Level Shifter\n(Protects ESP32 GPIOs)",
            ha="center", va="center", fontsize=7.5, color=text_sub)
    ax.annotate("", xy=(74.8, 37), xytext=(69.2, 32), arrowprops=dict(arrowstyle="<->", color="#FACC15" if is_dark else "#CA8A04", lw=1.8))

    ax.add_patch(FancyBboxPatch((75, 18), 23, 12, boxstyle="round,pad=0.3,rounding_size=1",
                                facecolor=card, edgecolor="#A855F7", lw=1.8))
    ax.text(86.5, 27, "DFPlayer Mini + 3W Spk", ha="center", va="center", fontsize=8.8, fontweight="bold", color="#A855F7")
    ax.text(86.5, 22, "microSD: 001/002/003.mp3\n1k Ohm Resistor on TX2->RX", ha="center", va="center", fontsize=7.5, color=text_sub)
    ax.annotate("", xy=(74.8, 25), xytext=(69.2, 26), arrowprops=dict(arrowstyle="<->", color="#A855F7", lw=1.8))

    ax.add_patch(FancyBboxPatch((75, 5), 23, 10, boxstyle="round,pad=0.3,rounding_size=1",
                                facecolor=card, edgecolor="#EF4444", lw=1.8))
    ax.text(86.5, 12.2, "Red / Yellow / Green LEDs", ha="center", va="center", fontsize=8.8, fontweight="bold", color="#EF4444")
    ax.text(86.5, 8.0, "220-330 Ohm Resistors", ha="center", va="center", fontsize=7.5, color=text_sub)
    ax.annotate("", xy=(74.8, 12), xytext=(69.2, 18), arrowprops=dict(arrowstyle="->", color="#EF4444", lw=1.8))

    # Bottom Power Supply Note (Cleanly centered, zero overlap with right LED card)
    ax.add_patch(FancyBboxPatch((26, 2), 46, 8, boxstyle="round,pad=0.2,rounding_size=0.8",
                                facecolor="#7F1D1D" if is_dark else "#FEF2F2", edgecolor="#EF4444", lw=1.5))
    ax.text(49, 6.0, "Regulated 5V DC Supply (Common GND)\nNO Mains Electricity on Track | NO 5V on ESP32 GPIOs",
            ha="center", va="center", fontsize=7.6, fontweight="bold", color="#FCA5A5" if is_dark else "#991B1B")

    _save(fig, os.path.join(OUT_DARK if is_dark else OUT_LIGHT, "wiring_block_diagram.png"))


if __name__ == "__main__":
    for t in ("light", "dark"):
        draw_physical_board(t)
        draw_zone_isolation(t)
        draw_system_architecture(t)
        draw_state_machine(t)
        draw_dashboard_mockup(t)
        draw_timeline_gantt(t)
        draw_wiring_block(t)
    print("Diagrams generated successfully in:", OUT_LIGHT, "and", OUT_DARK)
