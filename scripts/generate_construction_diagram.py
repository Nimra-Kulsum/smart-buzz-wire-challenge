"""
Generate a dimensioned engineering-style top-view construction drawing
for the FIXED 120 cm x 60 cm Buzz Wire Game board.
Internal track dimensions are clearly labelled as proposed for approval.
"""

import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_PATH = os.path.join(ROOT_DIR, "docs", "diagrams", "board_construction_120x60.png")
os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
plt.rcParams["font.family"] = "DejaVu Sans"


def draw_construction_plan():
    fig, ax = plt.subplots(figsize=(13.0, 7.6), facecolor="#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(-12, 130)
    ax.set_ylim(-14, 74)
    ax.set_aspect("equal")
    ax.axis("off")

    # Title & Fixed/Approval Banner
    ax.text(60, 71.0, "TOP-VIEW CONSTRUCTION DRAWING — FIXED BOARD: 120.0 cm × 60.0 cm",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color="#0F294A")
    ax.text(60, 67.5, "Board Dimensions FIXED (120 × 60 cm)  |  Internal Track Layout & Segment Lengths PROPOSED Pending Approval",
            ha="center", va="center", fontsize=9.5, fontweight="bold", color="#B45309",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#FEF3C7", edgecolor="#F59E0B"))

    # Outer Fixed 120 x 60 cm Board
    ax.add_patch(Rectangle((0, 0), 120, 60, facecolor="#F8FAFC", edgecolor="#0F294A", lw=2.6))

    # Subtle 10 cm engineering grid inside board
    for gx in range(10, 120, 10):
        ax.plot([gx, gx], [0, 60], color="#E2E8F0", lw=0.6, zorder=0)
    for gy in range(10, 60, 10):
        ax.plot([0, 120], [gy, gy], color="#E2E8F0", lw=0.6, zorder=0)

    # Outer Width Dimension (120.0 cm)
    ax.annotate("", xy=(0, 63.2), xytext=(120, 63.2), arrowprops=dict(arrowstyle="<->", color="#0F294A", lw=1.8))
    ax.plot([0, 0], [60, 64.5], color="#0F294A", lw=1)
    ax.plot([120, 120], [60, 64.5], color="#0F294A", lw=1)
    ax.text(60, 64.5, "FIXED BOARD LENGTH: 120.0 cm", ha="center", va="center",
            fontsize=9.5, fontweight="bold", color="#0F294A",
            bbox=dict(boxstyle="square,pad=0.15", facecolor="#FFFFFF", edgecolor="none"))

    # Outer Depth Dimension (60.0 cm)
    ax.annotate("", xy=(-5.5, 0), xytext=(-5.5, 60), arrowprops=dict(arrowstyle="<->", color="#0F294A", lw=1.8))
    ax.plot([-7, 0], [0, 0], color="#0F294A", lw=1)
    ax.plot([-7, 0], [60, 60], color="#0F294A", lw=1)
    ax.text(-8.5, 30, "FIXED WIDTH:\n60.0 cm", ha="center", va="center", rotation=90,
            fontsize=9.5, fontweight="bold", color="#0F294A")

    # Active Track Corridor (X=5..115, Y=6..46 -> 110 x 40 cm)
    ax.add_patch(Rectangle((5, 6), 110, 40, facecolor="#FFFFFF", edgecolor="#94A3B8", lw=1.2, linestyle="--", zorder=1))
    ax.text(114, 44.2, "Active Track Corridor: 110 × 40 cm", ha="right", va="center",
            fontsize=8.0, style="italic", color="#64748B")

    # Rear Electronics & USB Bay (Y=46..58, X=5..115)
    ax.add_patch(FancyBboxPatch((5, 47.5), 110, 10.5, boxstyle="round,pad=0.2,rounding_size=0.8",
                                facecolor="#EFF6FF", edgecolor="#2563EB", lw=1.6, zorder=2))
    ax.text(7, 56.2, "REAR ELECTRONICS BAY (Y = 47.5 – 58.0 cm)", ha="left", va="center",
            fontsize=8.2, fontweight="bold", color="#1E40AF")

    # Optional Front/Rear Control Buttons (D7/D8/D9)
    ax.add_patch(FancyBboxPatch((8, 49.0), 18, 5.5, boxstyle="round,pad=0.15,rounding_size=0.5",
                                facecolor="#FFFFFF", edgecolor="#06B6D4", lw=1.4, zorder=3))
    ax.text(17, 51.7, "Opt. Buttons\nSTART/PAUSE/RST\n(D7 / D8 / D9)", ha="center", va="center",
            fontsize=7.2, fontweight="bold", color="#0E7490")

    # Screw Terminal Block
    ax.add_patch(FancyBboxPatch((30, 49.5), 16, 4.8, boxstyle="round,pad=0.15,rounding_size=0.4",
                                facecolor="#FFFFFF", edgecolor="#475569", lw=1.4, zorder=3))
    ax.text(38, 51.9, "Terminal Strip\n(Zones -> Uno)", ha="center", va="center", fontsize=7.4, color="#334155")

    # Arduino Uno Enclosure
    ax.add_patch(FancyBboxPatch((48.5, 48.5), 23, 7.2, boxstyle="round,pad=0.15,rounding_size=0.6",
                                facecolor="#ECFEFF", edgecolor="#0891B2", lw=2.0, zorder=3))
    ax.text(60, 52.8, "ARDUINO UNO\n(20 × 7.2 cm Enclosure)", ha="center", va="center",
            fontsize=7.6, fontweight="bold", color="#0E7490")
    ax.text(60, 49.6, "D2-D5 Zones | D6 Finish | GND", ha="center", va="center", fontsize=6.6, color="#155E75")

    # USB Cable exiting rear edge (X=60, Y=60)
    ax.annotate("", xy=(60, 62.5), xytext=(60, 55.8), arrowprops=dict(arrowstyle="->", color="#2563EB", lw=2.2))
    ax.text(73.5, 52.0, "USB Cable Exit (Rear Edge)\n-> Windows 11 Laptop\n(Audio + Dashboard)",
            ha="left", va="center", fontsize=7.6, fontweight="bold", color="#1E40AF")

    # Start Area (X=5..13, Y=18..34)
    ax.add_patch(FancyBboxPatch((5.5, 19), 7.5, 13, boxstyle="round,pad=0.15,rounding_size=0.6",
                                facecolor="#D1FAE5", edgecolor="#059669", lw=1.8, zorder=3))
    ax.text(9.25, 25.5, "START\nREST\nPAD\n(8 cm)", ha="center", va="center",
            fontsize=7.8, fontweight="bold", color="#065F46")

    # 4 Zones (Exact Coordinates: Z1 13..34, Gap 34..36, Z2 36..58, Gap 58..60, Z3 60..83, Gap 83..85, Z4 85..106, Gap 106..108)
    # Zone 1: Easy Curve (13.5..33.5)
    z1_x = np.linspace(13.5, 33.5, 60)
    z1_y = 25.5 + 8.0 * np.sin((z1_x - 13.5) / 20.0 * np.pi)
    ax.plot(z1_x, z1_y, color="#10B981", lw=4.8, solid_capstyle="round", zorder=4)

    # Zone 2: Sharp Corner (36.5..57.5)
    z2_x = [36.5, 42.0, 47.0, 52.0, 57.5]
    z2_y = [25.5, 36.0, 17.5, 36.0, 25.5]
    ax.plot(z2_x, z2_y, color="#F59E0B", lw=4.8, solid_capstyle="round", solid_joinstyle="miter", zorder=4)

    # Zone 3: Narrow Zig-Zag (60.5..82.5)
    z3_x = [60.5, 64.2, 67.9, 71.6, 75.3, 79.0, 82.5]
    z3_y = [25.5, 36.2, 15.0, 36.2, 15.0, 36.2, 25.5]
    ax.plot(z3_x, z3_y, color="#F97316", lw=4.8, solid_capstyle="round", solid_joinstyle="miter", zorder=4)

    # Zone 4: Final Challenge (85.5..105.5)
    z4_x = np.linspace(85.5, 105.5, 80)
    z4_y = 25.5 + 10.5 * np.sin((z4_x - 85.5) / 20.0 * 3 * np.pi)
    ax.plot(z4_x, z4_y, color="#EF4444", lw=4.8, solid_capstyle="round", zorder=4)

    # Finish Pad Area (108..115)
    ax.add_patch(FancyBboxPatch((108.0, 19), 7.0, 13, boxstyle="round,pad=0.15,rounding_size=0.6",
                                facecolor="#DBEAFE", edgecolor="#2563EB", lw=1.8, zorder=3))
    ax.text(111.5, 25.5, "FINISH\nPAD\n(D6)\n(7 cm)", ha="center", va="center",
            fontsize=7.6, fontweight="bold", color="#1E40AF")

    # 9 Insulated Mounting Posts & 2.0 cm Insulator Gaps
    mount_xs = [13.2, 34.0, 36.0, 58.0, 60.0, 83.0, 85.0, 106.0, 108.0]
    for mx in mount_xs:
        ax.add_patch(Circle((mx, 25.5), 0.85, facecolor="#334155", edgecolor="#FFFFFF", lw=1.0, zorder=5))
    for gx in [35.0, 59.0, 84.0, 107.0]:
        ax.add_patch(FancyBboxPatch((gx - 0.9, 23.8), 1.8, 3.4, boxstyle="round,pad=0.05",
                                    facecolor="#475569", edgecolor="#CBD5E1", lw=1.0, zorder=4))
        ax.text(gx, 16.5 if gx == 107.0 else 20.8, "2 cm\nGap", ha="center", va="center",
                fontsize=6.5, fontweight="bold", color="#475569")

    # Zone Labels above track
    z_labels = [
        (23.5, 41.2, "ZONE 1: Easy Curve\n21.0 cm (D2)", "#059669"),
        (47.0, 41.2, "ZONE 2: Sharp Corner\n22.0 cm (D3)", "#B45309"),
        (71.5, 41.2, "ZONE 3: Narrow Zig-Zag\n23.0 cm (D4)", "#C2410C"),
        (95.5, 41.2, "ZONE 4: Final Challenge\n21.0 cm (D5)", "#DC2626"),
    ]
    for lx, ly, ltxt, lcol in z_labels:
        ax.text(lx, ly, ltxt, ha="center", va="center", fontsize=7.8, fontweight="bold", color=lcol)

    # Handheld Metal Loop & Clearance Annotation
    ax.add_patch(Circle((47.0, 29.0), 1.6, facecolor="none", edgecolor="#2563EB", lw=2.2, zorder=6))
    ax.plot([47.0, 47.0], [27.4, 15.0], color="#2563EB", lw=2.2, zorder=6)
    ax.add_patch(FancyBboxPatch((45.6, 8.2), 2.8, 6.8, boxstyle="round,pad=0.1,rounding_size=0.4",
                                facecolor="#1E293B", edgecolor="#64748B", lw=1.2, zorder=6))
    ax.text(49.5, 11.2, "Handheld Loop (Ø 3.0 cm)\n+ 12 cm Grip (GND Wire)", ha="left", va="center",
            fontsize=7.3, fontweight="bold", color="#1E40AF")

    # Front Strain-Relief Anchor for Loop GND Wire
    ax.add_patch(Circle((60, 3.0), 1.1, facecolor="#2563EB", edgecolor="#FFFFFF", lw=1.2, zorder=5))
    ax.text(62.2, 3.0, "Loop GND Anchor (X=60, Y=3 cm) — 150 cm Flexible Cord",
            ha="left", va="center", fontsize=7.6, fontweight="bold", color="#1E40AF")
    ax.text(27.5, 3.0, "PLAYER STANDING SIDE (Front Margin: 6.0 cm)",
            ha="center", va="center", fontsize=7.8, fontweight="bold", color="#334155")

    # Horizontal Segment Dimension Strip at Bottom (below board)
    seg_dims = [
        (0, 5, "5"), (5, 13, "8"), (13, 34, "21"), (34, 36, "2"),
        (36, 58, "22"), (58, 60, "2"), (60, 83, "23"), (83, 85, "2"),
        (85, 106, "21"), (106, 108, "2"), (108, 115, "7"), (115, 120, "5")
    ]
    for x0, x1, txt in seg_dims:
        ax.plot([x0, x0], [-4.5, 0], color="#64748B", lw=0.8, linestyle=":")
        ax.plot([x1, x1], [-4.5, 0], color="#64748B", lw=0.8, linestyle=":")
        ax.annotate("", xy=(x1, -3.2), xytext=(x0, -3.2), arrowprops=dict(arrowstyle="<->", color="#334155", lw=1.0))
        ax.text((x0 + x1) / 2, -5.8, f"{txt}", ha="center", va="center", fontsize=7.5, fontweight="bold", color="#0F294A")
    ax.text(60, -9.8, "Horizontal Breakdown (cm): 5 + 8 (Start) + 21 (Z1) + 2 + 22 (Z2) + 2 + 23 (Z3) + 2 + 21 (Z4) + 2 + 7 (Finish) + 5 = 120.0 cm Total",
            ha="center", va="center", fontsize=8.3, fontweight="bold", color="#0F294A")

    # Corner Mounting Holes (4 corners)
    for cx, cy in [(2.5, 2.5), (117.5, 2.5), (2.5, 57.5), (117.5, 57.5)]:
        ax.add_patch(Circle((cx, cy), 0.9, facecolor="#FFFFFF", edgecolor="#0F294A", lw=1.4))

    fig.savefig(OUT_PATH, dpi=240, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    print("Generated:", OUT_PATH)


if __name__ == "__main__":
    draw_construction_plan()
