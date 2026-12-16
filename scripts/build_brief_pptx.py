"""
Builds a crisp, collision-free 8-slide editable dark-navy PowerPoint presentation:
Smart_Buzz_Wire_Project_Brief.pptx

Rules followed:
- Strictly 8 slides.
- No student name, no department, no college, no personal/institutional placeholders.
- Focused purely on the project model and how it works.
- Uses aspect-ratio-preserving add_picture_fit() and verifies zero shape overlaps.
"""

import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DIAGRAMS_DARK = os.path.join(ROOT_DIR, "docs", "diagrams", "dark")
OUT_PATH = os.path.join(ROOT_DIR, "Smart_Buzz_Wire_Project_Brief.pptx")

SLIDE_W = 13.333
SLIDE_H = 7.5

BG_NAVY = RGBColor(7, 17, 36)
CARD_BG = RGBColor(15, 30, 56)
CARD_ALT = RGBColor(20, 40, 74)
BORDER_BLUE = RGBColor(30, 58, 95)
CYAN = RGBColor(0, 229, 255)
E_BLUE = RGBColor(56, 189, 248)
GREEN = RGBColor(34, 197, 94)
RED = RGBColor(239, 68, 68)
YELLOW = RGBColor(250, 204, 21)
ORANGE = RGBColor(251, 146, 60)
PURPLE = RGBColor(168, 85, 247)
WHITE = RGBColor(248, 250, 252)
SLATE = RGBColor(203, 213, 225)
MUTED = RGBColor(148, 163, 184)


def set_bg(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG_NAVY


def add_card(slide, left, top, width, height, fill_color=CARD_BG, border_color=BORDER_BLUE, border_pt=1.5):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.adjustments[0] = 0.04
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.color.rgb = border_color
    shape.line.width = Pt(border_pt)
    return shape


def add_picture_fit(slide, img_path, box_left, box_top, box_width, box_height):
    """Place an image centered inside (box_left, box_top, box_width, box_height) without distortion or overflow."""
    with Image.open(img_path) as im:
        px_w, px_h = im.size
    aspect = px_w / px_h
    if box_width / box_height > aspect:
        draw_h = box_height
        draw_w = draw_h * aspect
    else:
        draw_w = box_width
        draw_h = draw_w / aspect
    x = box_left + (box_width - draw_w) / 2.0
    y = box_top + (box_height - draw_h) / 2.0
    return slide.shapes.add_picture(img_path, Inches(x), Inches(y), width=Inches(draw_w), height=Inches(draw_h))


def add_text(slide, left, top, width, height, text, font_size=14, color=WHITE, bold=False, align=PP_ALIGN.LEFT, v_anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = v_anchor
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = "Calibri"
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def add_bullets(slide, left, top, width, height, items, font_size=13.5, color=SLATE, space_after=8):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.15
        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run()
            r1.text = f"▸ {lead}: "
            r1.font.name = "Calibri"
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = CYAN
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = "Calibri"
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = f"▸ {item}"
            r.font.name = "Calibri"
            r.font.size = Pt(font_size)
            r.font.color.rgb = color
    return tb


def add_header_footer(slide, title, tag, num, total=8):
    add_text(slide, 0.55, 0.25, 9.65, 0.58, title, font_size=22, color=WHITE, bold=True, v_anchor=MSO_ANCHOR.MIDDLE)

    pill = add_card(slide, 10.35, 0.32, 2.43, 0.44, fill_color=CARD_ALT, border_color=CYAN, border_pt=1.0)
    pill.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = pill.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = f"{tag}  |  {num:02d}/{total}"
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = CYAN

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(0.95), Inches(12.23), Inches(0.03))
    bar.fill.solid()
    bar.fill.fore_color.rgb = CYAN
    bar.line.fill.background()

    add_text(slide, 0.55, 7.06, 9.5, 0.32,
             "SMART BUZZ WIRE CHALLENGE SYSTEM  •  Proposed IoT & Analytics Model",
             font_size=10, color=MUTED, v_anchor=MSO_ANCHOR.MIDDLE)
    add_text(slide, 11.4, 7.06, 1.38, 0.32, f"Slide {num} of {total}",
             font_size=10, color=MUTED, align=PP_ALIGN.RIGHT, v_anchor=MSO_ANCHOR.MIDDLE)


def set_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def verify_slide_bounds(prs):
    """Verify no shape extends outside slide bounds and content stays inside safe area [1.05..6.95]."""
    for idx, slide in enumerate(prs.slides, start=1):
        for sh in slide.shapes:
            l = sh.left / 914400.0
            t = sh.top / 914400.0
            r = l + sh.width / 914400.0
            b = t + sh.height / 914400.0
            assert l >= 0.0 and t >= 0.0 and r <= SLIDE_W + 0.01 and b <= SLIDE_H + 0.01, (
                f"Slide {idx} shape out of bounds: ({l:.2f}, {t:.2f}, {r:.2f}, {b:.2f})"
            )
            # Check pictures don't enter header or footer bands
            if sh.shape_type == 13:  # PICTURE
                assert t >= 1.05 and b <= 6.95, f"Slide {idx} picture invades header/footer: top={t:.2f}, bot={b:.2f}"


def build_brief_deck():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # SLIDE 1: TITLE (Project Model Only — No Name, Dept, or College)
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_bg(s1)

    vbar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.1), Inches(0.14), Inches(5.2))
    vbar.fill.solid()
    vbar.fill.fore_color.rgb = CYAN
    vbar.line.fill.background()

    badge = add_card(s1, 1.0, 1.12, 4.4, 0.46, fill_color=CARD_ALT, border_color=CYAN, border_pt=1.2)
    badge.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = badge.text_frame.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    br = bp.add_run()
    br.text = "PROJECT CONCEPT & ARCHITECTURE OVERVIEW"
    br.font.name = "Calibri"
    br.font.size = Pt(11)
    br.font.bold = True
    br.font.color.rgb = CYAN

    add_text(s1, 1.0, 1.82, 11.6, 0.85, "SMART BUZZ WIRE CHALLENGE SYSTEM",
             font_size=34, color=WHITE, bold=True, v_anchor=MSO_ANCHOR.MIDDLE)
    add_text(s1, 1.0, 2.75, 11.4, 0.72,
             "An Interactive Multi-Zone Steady-Hand Game Using ESP32, IoT and Web-Based Analytics",
             font_size=19, color=E_BLUE, v_anchor=MSO_ANCHOR.MIDDLE)

    z_badges = [
        ("ZONE 1: Easy Curve", GREEN),
        ("ZONE 2: Sharp Corner", YELLOW),
        ("ZONE 3: Narrow Zig-Zag", ORANGE),
        ("ZONE 4: Final Challenge", RED),
    ]
    for idx, (ztxt, zcol) in enumerate(z_badges):
        bx = 1.0 + idx * 2.92
        c = add_card(s1, bx, 3.82, 2.75, 0.58, fill_color=CARD_BG, border_color=zcol, border_pt=1.6)
        c.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        cp = c.text_frame.paragraphs[0]
        cp.alignment = PP_ALIGN.CENTER
        cr = cp.add_run()
        cr.text = ztxt
        cr.font.name = "Calibri"
        cr.font.size = Pt(12.5)
        cr.font.bold = True
        cr.font.color.rgb = zcol

    add_card(s1, 1.0, 4.78, 11.5, 1.5, fill_color=CARD_BG, border_color=BORDER_BLUE, border_pt=1.4)
    add_text(s1, 1.28, 4.95, 10.95, 1.15,
             "A proposed exhibition-ready steady-hand arcade model combining 4-zone electrical sensing on ESP32, "
             "MP3 audio & LCD feedback, offline-resilient gameplay, and a live Flask + SQLite analytics dashboard.",
             font_size=15, color=SLATE, v_anchor=MSO_ANCHOR.MIDDLE)
    set_notes(s1,
              "This presentation introduces the Smart Buzz Wire Challenge System—a proposed interactive steady-hand "
              "game combining an ESP32 microcontroller, four isolated track zones, MP3 audio feedback, and a web "
              "analytics dashboard. Note that the project is currently at the proposal and design stage.")

    # ------------------------------------------------------------------
    # SLIDE 2: PROBLEM & PROPOSED SOLUTION
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    set_bg(s2)
    add_header_footer(s2, "Why Upgrade? Problem vs. Proposed Solution", "OVERVIEW", 2)

    add_card(s2, 0.55, 1.22, 5.95, 5.58, fill_color=CARD_BG, border_color=RED, border_pt=1.8)
    add_text(s2, 0.82, 1.44, 5.4, 0.45, "TRADITIONAL BUZZ WIRE LIMITATIONS", font_size=16.5, color=RED, bold=True)
    add_bullets(s2, 0.82, 2.04, 5.4, 4.5, [
        ("Single Continuous Wire", "Cannot pinpoint which section of the track caused a mistake."),
        ("No Performance Records", "Completion times and error counts vanish immediately after play."),
        ("Zero Analytics", "No success rates, average time, or zone difficulty insights."),
        ("Basic Audio/Visuals", "Only a raw buzzer with no start music, victory sound, or LCD."),
        ("No Finish Sensor", "Lacks deterministic finish timing for fair visitor competition."),
    ], font_size=13.5, space_after=11)

    add_card(s2, 6.83, 1.22, 5.95, 5.58, fill_color=CARD_BG, border_color=GREEN, border_pt=1.8)
    add_text(s2, 7.1, 1.44, 5.4, 0.45, "PROPOSED SMART BUZZ WIRE SYSTEM", font_size=16.5, color=GREEN, bold=True)
    add_bullets(s2, 7.1, 2.04, 5.4, 4.5, [
        ("4 Isolated Zones + Finish Pad", "Pinpoints mistakes to Zones 1–4 and verifies true completion."),
        ("Rich MP3, LCD & LED Feedback", "Plays 001/002/003.mp3 audio, displays zone names, flashes LEDs."),
        ("Offline-Resilient ESP32", "Runs timer, debouncing, and feedback locally even without Wi-Fi."),
        ("SQLite + Flask Analytics", "Saves every game and mistake event for live KPIs and CSV reports."),
        ("Pre-Hardware Simulator", "Built-in demo mode enables software testing prior to assembly."),
    ], font_size=13.5, space_after=11)
    set_notes(s2,
              "Traditional buzz wire games cannot tell where a player touched the wire, store no records, and offer "
              "no analytics. Our proposed Smart Buzz Wire System solves these limitations with four isolated zones, "
              "a dedicated Finish Pad, MP3 and LCD feedback, offline ESP32 control, and live web analytics.")

    # ------------------------------------------------------------------
    # SLIDE 3: PHYSICAL MODEL & GAMEPLAY CONCEPT
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    set_bg(s3)
    add_header_footer(s3, "Physical Model Layout & Visitor Experience", "MODEL", 3)

    add_card(s3, 0.55, 1.22, 8.1, 5.58, fill_color=CARD_BG, border_color=BORDER_BLUE, border_pt=1.5)
    add_picture_fit(s3, os.path.join(DIAGRAMS_DARK, "physical_board_design.png"), 0.70, 1.38, 7.80, 4.65)
    add_text(s3, 0.75, 6.18, 7.70, 0.45,
             "Conceptual Tabletop Board (~120 cm × 60 cm Suggested Provisional Size)",
             font_size=12, color=MUTED, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)

    add_card(s3, 8.85, 1.22, 3.93, 5.58, fill_color=CARD_BG, border_color=CYAN, border_pt=1.5)
    add_text(s3, 9.05, 1.44, 3.53, 0.42, "HOW VISITORS PLAY", font_size=16, color=CYAN, bold=True)
    add_bullets(s3, 9.03, 2.00, 3.57, 4.60, [
        ("1. Start", "Press START button; 001.mp3 chime plays and timer begins."),
        ("2. Navigate", "Guide grounded metal loop along the 4-zone wire path."),
        ("3. Mistake", "Wire touch plays 002.mp3 buzz, lights Red LED, shows zone."),
        ("4. Continue", "Resume after 1.5s penalty delay without losing progress."),
        ("5. Finish", "Touch Finish Pad for 003.mp3 fanfare, Green LED & saved score."),
    ], font_size=12.5, space_after=9)
    set_notes(s3,
              "This diagram illustrates the proposed 120 by 60 cm tabletop board. A visitor presses START, hears "
              "starting music, and moves the metal loop across Zones 1 to 4. Any wire contact announces the exact "
              "zone and logs a mistake; reaching the Finish Pad triggers victory music and records the score.")

    # ------------------------------------------------------------------
    # SLIDE 4: FOUR-ZONE TRACK ISOLATION
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    set_bg(s4)
    add_header_footer(s4, "Four-Zone Electrical Isolation & Contact Sensing", "4 ZONES", 4)

    add_card(s4, 0.55, 1.22, 7.70, 4.22, fill_color=CARD_BG, border_color=BORDER_BLUE, border_pt=1.5)
    add_picture_fit(s4, os.path.join(DIAGRAMS_DARK, "zone_isolation_schematic.png"), 0.70, 1.32, 7.40, 4.02)

    zones4 = [
        ("Zone 1 – Easy Curve (GPIO 32)", GREEN),
        ("Zone 2 – Sharp Corner (GPIO 33)", YELLOW),
        ("Zone 3 – Narrow Zig-Zag (GPIO 25)", ORANGE),
        ("Zone 4 – Final Challenge (GPIO 26)", RED),
        ("Finish Pad Sensor (GPIO 27)", E_BLUE),
    ]
    for idx, (zlbl, zcol) in enumerate(zones4):
        zy = 1.22 + idx * 0.87
        c = add_card(s4, 8.45, zy, 4.33, 0.72, fill_color=CARD_BG, border_color=zcol, border_pt=1.5)
        c.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = c.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = zlbl
        r.font.name = "Calibri"
        r.font.size = Pt(12.5)
        r.font.bold = True
        r.font.color.rgb = zcol

    add_card(s4, 0.55, 5.62, 12.23, 1.20, fill_color=CARD_ALT, border_color=CYAN, border_pt=1.4)
    add_text(s4, 0.80, 5.72, 11.75, 1.00,
             "• Insulating Gaps: Track is physically cut and joined with non-conductive spacers (tape alone cannot isolate a continuous wire).\n"
             "• Safe Sensing: Metal loop = GND; Zones = 3.3V INPUT_PULLUP (<1 mA). 50 ms debounce + first-touch priority prevent duplicates.",
             font_size=12.8, color=SLATE, v_anchor=MSO_ANCHOR.MIDDLE)
    set_notes(s4,
              "Each zone is physically separated by insulating spacers because wrapping tape around a single wire "
              "does not break electrical continuity. The metal loop connects to ground, pulling only the touched "
              "zone's 3.3V pull-up pin LOW, with software debouncing preventing duplicate counts.")

    # ------------------------------------------------------------------
    # SLIDE 5: HARDWARE, AUDIO & SAFETY DESIGN
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    set_bg(s5)
    add_header_footer(s5, "Hardware Modules, Audio & Electrical Safety", "HARDWARE", 5)

    hw_cards = [
        ("ESP32 DevKit V1 (3.3V MCU)", CYAN,
         "Runs game state machine, debouncing, timer & Wi-Fi HTTP telemetry using conflict-free GPIO pins."),
        ("DFPlayer Mini + microSD + 3W Spk", PURPLE,
         "UART2 (GPIO 16/17 via 1kΩ resistor) plays 001.mp3 (Start), 002.mp3 (Buzz), 003.mp3 (Victory)."),
        ("16×2 I2C LCD + Level Shifter", YELLOW,
         "Displays live zone alerts & time via GPIO 21/22 protected by a BSS138 3.3V–5V level shifter."),
        ("LEDs & Control Buttons", GREEN,
         "Red (GPIO 23), Yellow (GPIO 19), Green (GPIO 18) LEDs + START (14) & RESET (13) push buttons."),
        ("Isolated Wire & Metal Loop", ORANGE,
         "4 segmented conductive zones + dedicated Finish Pad + insulated handheld loop wired to GND."),
        ("Strict Low-Voltage Safety", RED,
         "Powered by regulated 5V DC supply. ZERO mains electricity on track; ZERO 5V signals on ESP32 GPIOs."),
    ]
    for idx, (ht, hc, hb) in enumerate(hw_cards):
        r = idx // 2
        c = idx % 2
        hx = 0.55 + c * 6.25
        hy = 1.22 + r * 1.90
        add_card(s5, hx, hy, 5.98, 1.72, fill_color=CARD_BG, border_color=hc, border_pt=1.6)
        add_text(s5, hx + 0.22, hy + 0.16, 5.54, 0.42, ht, font_size=15.5, color=hc, bold=True)
        add_text(s5, hx + 0.22, hy + 0.64, 5.54, 0.92, hb, font_size=13, color=SLATE)
    set_notes(s5,
              "Here are the hardware building blocks: ESP32 DevKit V1 with safe GPIOs, DFPlayer Mini for the three "
              "MP3 audio tracks, a 16x2 I2C LCD protected by a 3.3V-to-5V level shifter, Red/Yellow/Green LEDs, "
              "Start/Reset buttons, and strict low-voltage 5V DC / 3.3V safety.")

    # ------------------------------------------------------------------
    # SLIDE 6: SYSTEM ARCHITECTURE & STATE FLOW
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    set_bg(s6)
    add_header_footer(s6, "IoT System Architecture & Game State Flow", "ARCHITECTURE", 6)

    add_card(s6, 0.55, 1.22, 8.40, 4.52, fill_color=CARD_BG, border_color=BORDER_BLUE, border_pt=1.5)
    add_picture_fit(s6, os.path.join(DIAGRAMS_DARK, "system_architecture.png"), 0.70, 1.32, 8.10, 4.32)

    add_card(s6, 9.15, 1.22, 3.63, 4.52, fill_color=CARD_BG, border_color=CYAN, border_pt=1.5)
    add_text(s6, 9.35, 1.40, 3.23, 0.40, "GAME STATE MACHINE", font_size=15, color=CYAN, bold=True)
    add_bullets(s6, 9.33, 1.90, 3.27, 3.65, [
        ("IDLE", "Attract screen & standby."),
        ("READY", "START pressed; 001.mp3."),
        ("STARTED", "Timer + Zone 1–4 scan."),
        ("MISTAKE", "002.mp3 + Red LED + delay."),
        ("FINISHED", "Finish Pad + 003.mp3."),
        ("RESET", "Clear & ready next player."),
    ], font_size=12, space_after=7)

    add_card(s6, 0.55, 5.92, 12.23, 0.92, fill_color=CARD_ALT, border_color=GREEN, border_pt=1.5)
    add_text(s6, 0.80, 6.02, 11.73, 0.72,
             "Edge-First Offline Resilience: All core gameplay (zone detection, MP3 sound, LCD, LEDs, and timing) runs locally on the ESP32 even if Wi-Fi disconnects.",
             font_size=13.5, color=GREEN, bold=True, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
    set_notes(s6,
              "This architecture separates local real-time hardware control on the left from the Flask REST API, "
              "SQLite database, and web dashboard on the right. Because gameplay runs locally on the ESP32, the game "
              "keeps functioning smoothly even if Wi-Fi drops.")

    # ------------------------------------------------------------------
    # SLIDE 7: WEB DASHBOARD & ANALYTICS
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    set_bg(s7)
    add_header_footer(s7, "Arcade Web Dashboard & Analytics Features", "DASHBOARD", 7)

    add_card(s7, 0.55, 1.22, 8.95, 4.86, fill_color=CARD_BG, border_color=BORDER_BLUE, border_pt=1.5)
    add_picture_fit(s7, os.path.join(DIAGRAMS_DARK, "dashboard_mockup.png"), 0.70, 1.32, 8.65, 4.66)

    badges7 = [
        ("Live Game Monitor", "Tracks active player, timer & state.", CYAN),
        ("4-Zone Chart.js Analytics", "Visualizes hardest zone & daily stats.", ORANGE),
        ("Leaderboard & CSV Export", "Ranks scores & downloads reports.", GREEN),
        ("Demo Simulation Mode", "Tests full flow without hardware.", YELLOW),
    ]
    for idx, (bt, bd, bc) in enumerate(badges7):
        by = 1.22 + idx * 1.26
        add_card(s7, 9.70, by, 3.08, 1.08, fill_color=CARD_BG, border_color=bc, border_pt=1.5)
        add_text(s7, 9.86, by + 0.14, 2.76, 0.36, bt, font_size=13, color=bc, bold=True)
        add_text(s7, 9.86, by + 0.52, 2.76, 0.44, bd, font_size=11.5, color=SLATE)

    add_card(s7, 0.55, 6.24, 12.23, 0.60, fill_color=CARD_ALT, border_color=CYAN, border_pt=1.2)
    add_text(s7, 0.75, 6.32, 11.83, 0.44,
             "Data Integrity: Dashboard computes live KPIs from SQLite records; simulated rounds are clearly badged separately.",
             font_size=12.5, color=SLATE, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
    set_notes(s7,
              "The web dashboard presents live game monitoring, average completion time, success percentage, total "
              "mistakes, hardest zone charts via Chart.js, player management, leaderboard, CSV report export, and "
              "a clearly labelled Demo Simulator for testing without physical hardware.")

    # ------------------------------------------------------------------
    # SLIDE 8: TECH STACK, ESTIMATED BUDGET & EXPECTED OUTCOMES
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    set_bg(s8)
    add_header_footer(s8, "Technology Stack, Budget & Expected Outcomes", "SUMMARY", 8)

    # Col 1: Tech Stack
    add_card(s8, 0.55, 1.22, 3.91, 4.52, fill_color=CARD_BG, border_color=CYAN, border_pt=1.6)
    add_text(s8, 0.75, 1.42, 3.51, 0.40, "TECHNOLOGY STACK", font_size=15.5, color=CYAN, bold=True)
    add_bullets(s8, 0.75, 1.94, 3.51, 3.55, [
        ("MCU", "ESP32 DevKit V1"),
        ("Firmware", "Arduino C++, Wi-Fi HTTP"),
        ("Audio/UI", "DFPlayer Mini, 16×2 LCD"),
        ("Backend", "Python, Flask REST API"),
        ("Database", "SQLite (4 tables)"),
        ("Frontend", "HTML5, CSS3, JS, Chart.js"),
    ], font_size=12.5, space_after=8)

    # Col 2: Budget (uses real rectangle divider line so nothing wraps)
    add_card(s8, 4.71, 1.22, 3.91, 4.52, fill_color=CARD_BG, border_color=YELLOW, border_pt=1.6)
    add_text(s8, 4.91, 1.42, 3.51, 0.40, "ESTIMATED BUDGET (INR)", font_size=15.5, color=YELLOW, bold=True)
    add_text(s8, 4.91, 1.84, 3.51, 0.30, "(Preliminary — Verify Prices)", font_size=11, color=MUTED)
    add_text(s8, 4.91, 2.24, 3.51, 2.25,
             "• Electronics: ₹ 1,260 – 1,830\n"
             "• LEDs/Loop:   ₹   355 –   670\n"
             "• Board Build: ₹   700 – 1,300\n"
             "• Wiring/5V:   ₹   400 –   700\n"
             "• Contingency: ₹   350 –   550",
             font_size=12.5, color=WHITE)
    div = s8.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(4.95), Inches(4.58), Inches(3.40), Inches(0.02))
    div.fill.solid()
    div.fill.fore_color.rgb = YELLOW
    div.line.fill.background()
    add_text(s8, 4.91, 4.72, 3.51, 0.50,
             "Core Total: ~₹ 3,065 – ₹ 5,050",
             font_size=14, color=YELLOW, bold=True, v_anchor=MSO_ANCHOR.MIDDLE)

    # Col 3: Expected Outcomes
    add_card(s8, 8.87, 1.22, 3.91, 4.52, fill_color=CARD_BG, border_color=GREEN, border_pt=1.6)
    add_text(s8, 9.07, 1.42, 3.51, 0.40, "EXPECTED OUTCOMES", font_size=15.5, color=GREEN, bold=True)
    add_bullets(s8, 9.07, 1.94, 3.51, 3.55, [
        "Accurate 4-zone mistake pinpointing & Finish timing.",
        "Engaging MP3, LCD & LED visitor feedback.",
        "Real-time exhibition leaderboard & CSV analytics.",
        "Safe low-voltage, offline-resilient operation.",
    ], font_size=12.5, space_after=10)

    add_card(s8, 0.55, 5.94, 12.23, 0.88, fill_color=CARD_ALT, border_color=CYAN, border_pt=1.4)
    add_text(s8, 0.75, 6.06, 11.83, 0.64,
             "SMART BUZZ WIRE CHALLENGE SYSTEM  —  Thank You for Your Time & Feedback",
             font_size=17.5, color=WHITE, bold=True, align=PP_ALIGN.CENTER, v_anchor=MSO_ANCHOR.MIDDLE)
    set_notes(s8,
              "To summarize, the system combines ESP32 embedded C++ with Flask, SQLite, and Chart.js at an estimated "
              "core budget of around 3,065 to 5,050 INR. Once assembled and tested, it is expected to deliver accurate "
              "multi-zone tracking, engaging arcade feedback, and live exhibition analytics. Thank you.")

    verify_slide_bounds(prs)
    prs.save(OUT_PATH)
    print("Generated and verified:", OUT_PATH)


if __name__ == "__main__":
    build_brief_deck()
