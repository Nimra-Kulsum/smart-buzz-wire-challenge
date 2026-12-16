"""
Builds Deliverable 2: Smart_Buzz_Wire_Project_Presentation.pptx
15-slide editable dark-navy technology exhibition PowerPoint presentation
with custom diagrams, clean typography, tables, and beginner-friendly presenter notes.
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
OUT_PATH = os.path.join(ROOT_DIR, "Smart_Buzz_Wire_Project_Presentation.pptx")

# Dark Navy Exhibition Palette
BG_NAVY = RGBColor(7, 17, 36)        # #071124
CARD_BG = RGBColor(15, 30, 56)       # #0F1E38
CARD_ALT = RGBColor(20, 40, 74)      # #14284A
BORDER_BLUE = RGBColor(30, 58, 95)   # #1E3A5F
CYAN = RGBColor(0, 229, 255)         # #00E5FF
E_BLUE = RGBColor(56, 189, 248)      # #38BDF8
GREEN = RGBColor(34, 197, 94)        # #22C55E
RED = RGBColor(239, 68, 68)          # #EF4444
YELLOW = RGBColor(250, 204, 21)      # #FACC15
ORANGE = RGBColor(251, 146, 60)      # #FB923C
PURPLE = RGBColor(168, 85, 247)      # #A855F7
WHITE = RGBColor(248, 250, 252)      # #F8FAFC
SLATE = RGBColor(203, 213, 225)      # #CBD5E1
MUTED = RGBColor(148, 163, 184)      # #94A3B8


def set_bg(slide, color=BG_NAVY):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_card(slide, left, top, width, height, fill_color=CARD_BG, border_color=BORDER_BLUE, border_pt=1.5):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.adjustments[0] = 0.04
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.color.rgb = border_color
    shape.line.width = Pt(border_pt)
    return shape


def add_text_box(slide, left, top, width, height, text, font_size=14, color=WHITE, bold=False, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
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


def add_bullets(slide, left, top, width, height, items, font_size=14, color=SLATE, space_after=8):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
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


def add_header_footer(slide, title, subtitle_tag, slide_num, total=15):
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(0.95), Inches(12.23), Inches(0.03))
    bar.fill.solid()
    bar.fill.fore_color.rgb = CYAN
    bar.line.fill.background()

    add_text_box(slide, 0.55, 0.28, 9.5, 0.55, title, font_size=24, color=WHITE, bold=True)
    # Tag pill on top right
    pill = add_card(slide, 10.2, 0.34, 2.55, 0.42, fill_color=CARD_ALT, border_color=CYAN, border_pt=1.0)
    tf = pill.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = f"{subtitle_tag}  |  {slide_num:02d}/{total}"
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = CYAN

    # Footer
    add_text_box(slide, 0.55, 7.08, 9.5, 0.3,
                 "SMART BUZZ WIRE CHALLENGE SYSTEM  •  Proposed Academic IoT Project",
                 font_size=10, color=MUTED)
    add_text_box(slide, 11.4, 7.08, 1.38, 0.3, f"Slide {slide_num} of {total}",
                 font_size=10, color=MUTED, align=PP_ALIGN.RIGHT)


def add_picture_fit(slide, img_path, box_left, box_top, box_width, box_height):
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


def set_notes(slide, text):
    notes = slide.notes_slide
    notes.notes_text_frame.text = text


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # SLIDE 1: TITLE
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_bg(s1)
    # Decorative left vertical accent bar
    vbar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(0.8), Inches(0.12), Inches(5.8))
    vbar.fill.solid()
    vbar.fill.fore_color.rgb = CYAN
    vbar.line.fill.background()

    # Proposal tag
    tag = add_card(s1, 0.95, 0.8, 3.9, 0.42, fill_color=CARD_ALT, border_color=CYAN, border_pt=1.2)
    p = tag.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "ACADEMIC PROJECT PROPOSAL  •  PRE-ASSEMBLY"
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = CYAN

    add_text_box(s1, 0.95, 1.42, 11.6, 0.85, "SMART BUZZ WIRE CHALLENGE SYSTEM",
                 font_size=34, color=WHITE, bold=True)
    add_text_box(s1, 0.95, 2.38, 11.4, 0.8,
                 "An Interactive Multi-Zone Steady-Hand Game Using ESP32, IoT and Web-Based Analytics",
                 font_size=19, color=E_BLUE)

    # 4 Zone preview badges
    z_badges = [
        ("ZONE 1: Easy Curve", GREEN),
        ("ZONE 2: Sharp Corner", YELLOW),
        ("ZONE 3: Narrow Zig-Zag", ORANGE),
        ("ZONE 4: Final Challenge", RED),
    ]
    for idx, (ztxt, zcol) in enumerate(z_badges):
        bx = 0.95 + idx * 2.92
        c = add_card(s1, bx, 3.35, 2.75, 0.52, fill_color=CARD_BG, border_color=zcol, border_pt=1.6)
        c.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        cp = c.text_frame.paragraphs[0]
        cp.alignment = PP_ALIGN.CENTER
        cr = cp.add_run()
        cr.text = ztxt
        cr.font.name = "Calibri"
        cr.font.size = Pt(12)
        cr.font.bold = True
        cr.font.color.rgb = zcol

    # Student & College Placeholder Card
    add_card(s1, 0.95, 4.25, 11.55, 2.35, fill_color=CARD_BG, border_color=BORDER_BLUE, border_pt=1.5)
    add_text_box(s1, 1.25, 4.42, 11.0, 0.35, "CANDIDATE & INSTITUTIONAL DETAILS (PLACEHOLDERS)",
                 font_size=12, color=CYAN, bold=True)
    add_text_box(s1, 1.25, 4.88, 5.4, 1.5,
                 "Student Name:  [Enter Student Name]\n"
                 "Register No.:  [Enter Register Number]\n"
                 "Department:    [Enter Department]",
                 font_size=14, color=SLATE)
    add_text_box(s1, 6.85, 4.88, 5.4, 1.5,
                 "College Name:   [Enter College Name]\n"
                 "Academic Year:  [2026–2027]\n"
                 "Submitted To:   [Enter Faculty Guide Name]",
                 font_size=14, color=SLATE)
    set_notes(s1,
              "Good morning respected faculty members. Today I am presenting our project proposal titled "
              "'Smart Buzz Wire Challenge System: An Interactive Multi-Zone Steady-Hand Game Using ESP32, IoT "
              "and Web-Based Analytics'. Please note this project is currently in the design and proposal stage; "
              "the physical prototype has not yet been assembled or tested.")

    # ------------------------------------------------------------------
    # SLIDE 2: INTRODUCTION
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    set_bg(s2)
    add_header_footer(s2, "Introduction: What Is a Buzz Wire Game?", "INTRODUCTION", 2)

    cards2 = [
        ("Classic Skill Game", CYAN,
         "A player guides a handheld metal loop along a bent conductive wire from START to FINISH without making contact."),
        ("Why It Excels at Exhibitions", GREEN,
         "Rules take 5 seconds to understand, drawing high visitor engagement at college tech fests and STEM open days."),
        ("The Smart IoT Upgrade", E_BLUE,
         "Adding an ESP32, four isolated zones, MP3 sound, LCD display, and web analytics turns a toy into an engineering showcase."),
    ]
    for idx, (ctitle, ccol, cbody) in enumerate(cards2):
        cx = 0.55 + idx * 4.18
        add_card(s2, cx, 1.35, 3.88, 3.35, fill_color=CARD_BG, border_color=ccol, border_pt=1.8)
        add_text_box(s2, cx + 0.22, 1.6, 3.44, 0.5, ctitle, font_size=18, color=ccol, bold=True)
        add_text_box(s2, cx + 0.22, 2.25, 3.44, 2.1, cbody, font_size=14.5, color=SLATE)

    add_card(s2, 0.55, 5.0, 12.23, 1.75, fill_color=CARD_ALT, border_color=CYAN, border_pt=1.4)
    add_text_box(s2, 0.85, 5.18, 11.6, 0.4, "PROPOSED PROJECT VISION", font_size=14, color=CYAN, bold=True)
    add_text_box(s2, 0.85, 5.6, 11.6, 0.95,
                 "Create a large (~120 cm × 60 cm suggested) interactive exhibition game where every mistake is pinpointed "
                 "to an exact difficulty zone, announced with arcade audio & visuals, and recorded live on a web leaderboard.",
                 font_size=15, color=WHITE)
    set_notes(s2,
              "A Buzz Wire game challenges steady hand control—guide a metal loop along a twisted wire without touching it. "
              "Visitors love it at college fests because anyone can play immediately. Our proposal upgrades this classic "
              "game with ESP32 sensing, four difficulty zones, MP3 audio, and real-time web analytics.")

    # ------------------------------------------------------------------
    # SLIDE 3: PROBLEM STATEMENT
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    set_bg(s3)
    add_header_footer(s3, "Problem Statement: Limitations of Traditional Buzz Wire", "PROBLEM", 3)

    probs = [
        ("1. Basic Touch Detection Only", "A single continuous wire only rings a buzzer—it cannot tell where on the track a player failed."),
        ("2. No Exact Mistake Location", "Organizers cannot identify which curve or obstacle is causing the highest mistakes."),
        ("3. No Player Performance Records", "Completion time and error counts are forgotten immediately after a visitor walks away."),
        ("4. Zero Analytics or Reporting", "Traditional setups provide no success rate, average duration, or exportable event logs."),
        ("5. Limited Interactive Feedback", "A plain buzzer lacks welcome music, victory fanfare, live LCD zone messages, or visual indicators."),
    ]
    for idx, (ptitle, pbody) in enumerate(probs):
        row = idx // 2
        col = idx % 2
        px = 0.55 + col * 6.25
        py = 1.25 + row * 1.85
        w = 12.23 if idx == 4 else 5.98
        add_card(s3, px, py, w, 1.62, fill_color=CARD_BG, border_color=RED, border_pt=1.5)
        add_text_box(s3, px + 0.22, py + 0.18, w - 0.44, 0.42, ptitle, font_size=16, color=RED, bold=True)
        add_text_box(s3, px + 0.22, py + 0.68, w - 0.44, 0.8, pbody, font_size=14, color=SLATE)
    set_notes(s3,
              "Traditional buzz wire games have five clear drawbacks: they only detect generic touch on one continuous wire, "
              "cannot identify the exact mistake zone, store no player records, offer no analytics, and give minimal feedback "
              "beyond a simple beep.")

    # ------------------------------------------------------------------
    # SLIDE 4: PROPOSED SOLUTION
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    set_bg(s4)
    add_header_footer(s4, "Proposed Solution: Smart Buzz Wire Challenge System", "SOLUTION", 4)

    sols = [
        ("4-Zone Electrical Isolation", GREEN,
         "Wire track split into 4 insulated segments + dedicated Finish Pad for exact mistake & completion detection."),
        ("Multi-Sensory Arcade Feedback", YELLOW,
         "DFPlayer Mini MP3 audio (Start, Buzz, Victory), 16x2 I2C LCD zone messages, and Red/Yellow/Green LEDs."),
        ("Offline-Resilient ESP32 Core", CYAN,
         "All real-time game rules, debouncing, and timing run locally on ESP32—gameplay never freezes if Wi-Fi drops."),
        ("Flask + SQLite Web Analytics", E_BLUE,
         "Dark arcade dashboard with live monitor, zone charts, leaderboard, CSV export, and pre-hardware Demo Mode."),
    ]
    for idx, (stitle, scol, sbody) in enumerate(sols):
        r = idx // 2
        c = idx % 2
        sx = 0.55 + c * 6.25
        sy = 1.3 + r * 2.7
        add_card(s4, sx, sy, 5.98, 2.42, fill_color=CARD_BG, border_color=scol, border_pt=1.8)
        add_text_box(s4, sx + 0.25, sy + 0.25, 5.48, 0.48, stitle, font_size=19, color=scol, bold=True)
        add_text_box(s4, sx + 0.25, sy + 0.9, 5.48, 1.3, sbody, font_size=15, color=SLATE)
    set_notes(s4,
              "Our proposed Smart Buzz Wire Challenge System solves every limitation through four pillars: four electrically "
              "isolated zones with a separate Finish Pad, rich audio-visual feedback, offline-resilient ESP32 local gameplay, "
              "and a live Flask plus SQLite analytics dashboard.")

    # ------------------------------------------------------------------
    # SLIDE 5: GAME DEMONSTRATION CONCEPT
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    set_bg(s5)
    add_header_footer(s5, "Game Demonstration Concept & Physical Layout", "CONCEPT", 5)

    s5.shapes.add_picture(os.path.join(DIAGRAMS_DARK, "physical_board_design.png"),
                          Inches(0.5), Inches(1.2), width=Inches(8.2))

    add_card(s5, 8.9, 1.25, 3.88, 5.55, fill_color=CARD_BG, border_color=CYAN, border_pt=1.5)
    add_text_box(s5, 9.1, 1.45, 3.48, 0.45, "VISITOR GAMEPLAY FLOW", font_size=16, color=CYAN, bold=True)
    add_bullets(s5, 9.08, 2.0, 3.52, 4.6, [
        ("1. Approach", "Visitor stands at front of ~120×60 cm (suggested) board."),
        ("2. Press START", "001.mp3 plays; LCD welcomes player; timer begins."),
        ("3. Navigate Track", "Guide grounded metal loop across Zones 1–4."),
        ("4. Mistake Handling", "002.mp3 buzzes + Red LED + LCD shows zone; continue after delay."),
        ("5. Touch Finish Pad", "003.mp3 plays + Green LED + time & mistakes saved."),
    ], font_size=13, space_after=10)
    set_notes(s5,
              "This illustration shows our suggested 120 by 60 cm tabletop board. A visitor stands in front, presses the "
              "green START button, hears the starting music, and guides the metal loop through Zones 1 to 4 toward the "
              "dedicated Finish Pad on the right. Every mistake triggers sound, Red LED, and LCD zone feedback.")

    # ------------------------------------------------------------------
    # SLIDE 6: FOUR-ZONE TRACK DESIGN
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    set_bg(s6)
    add_header_footer(s6, "Four-Zone Track Design & Difficulty Progression", "ZONE DESIGN", 6)

    zcards = [
        ("ZONE 1", "Easy Curve", "GPIO 32", GREEN, "Wide gentle arc at the start to build visitor confidence."),
        ("ZONE 2", "Sharp Corner", "GPIO 33", YELLOW, "Abrupt 90° angular bends demanding wrist rotation."),
        ("ZONE 3", "Narrow Zig-Zag", "GPIO 25", ORANGE, "Tight vertical oscillations testing steady precision."),
        ("ZONE 4", "Final Challenge", "GPIO 26", RED, "Compound curves leading directly to the Finish Pad."),
    ]
    for idx, (zn, zt, zg, zc, zd) in enumerate(zcards):
        zx = 0.55 + idx * 3.12
        add_card(s6, zx, 1.35, 2.92, 3.55, fill_color=CARD_BG, border_color=zc, border_pt=2.0)
        add_text_box(s6, zx + 0.18, 1.55, 2.56, 0.4, zn, font_size=14, color=zc, bold=True)
        add_text_box(s6, zx + 0.18, 1.98, 2.56, 0.55, zt, font_size=18, color=WHITE, bold=True)
        add_text_box(s6, zx + 0.18, 2.55, 2.56, 0.35, f"Input: {zg} (Pull-Up)", font_size=12, color=CYAN, bold=True)
        add_text_box(s6, zx + 0.18, 3.05, 2.56, 1.55, zd, font_size=13.5, color=SLATE)

    add_card(s6, 0.55, 5.18, 12.23, 1.58, fill_color=CARD_ALT, border_color=E_BLUE, border_pt=1.5)
    add_text_box(s6, 0.85, 5.33, 11.6, 0.38, "ELECTRICAL ISOLATION & DEDICATED FINISH SENSOR (GPIO 27)",
                 font_size=14.5, color=E_BLUE, bold=True)
    add_text_box(s6, 0.85, 5.75, 11.6, 0.85,
                 "Each zone wire is physically cut and joined with non-conductive nylon spacers (tape alone cannot break metallic "
                 "continuity). A separate Finish Pad on GPIO 27 verifies true completion rather than assuming the end of Zone 4.",
                 font_size=13.5, color=SLATE)
    set_notes(s6,
              "The track progresses from Easy Curve to Sharp Corner, Narrow Zig-Zag, and Final Challenge. Crucially, the "
              "wire is physically severed and joined with insulating spacers so each zone connects independently to its own "
              "ESP32 GPIO pin, ending at a dedicated Finish Pad on GPIO 27.")

    # ------------------------------------------------------------------
    # SLIDE 7: HARDWARE COMPONENTS
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    set_bg(s7)
    add_header_footer(s7, "Proposed Hardware Components & Verified Pin Plan", "HARDWARE", 7)

    hw_grid = [
        ("ESP32 DevKit V1", "Main 3.3V Wi-Fi MCU; runs state machine & HTTP telemetry. Safe GPIOs only (no strapping/flash pins).", CYAN),
        ("DFPlayer Mini + microSD + 3W Spk", "Plays MP3 audio (001–003.mp3) over UART2 (GPIO 16/17 with 1 kΩ RX resistor).", PURPLE),
        ("16x2 I2C LCD + Level Shifter", "Displays live timer, zone name & result via GPIO 21/22 protected by BSS138 3.3V–5V shifter.", YELLOW),
        ("Red / Yellow / Green LEDs", "GPIO 23 (Red mistake), GPIO 19 (Yellow warn), GPIO 18 (Green victory) via 220Ω resistors.", GREEN),
        ("START & RESET Buttons", "Momentary switches on GPIO 14 & GPIO 13 using safe internal INPUT_PULLUP to GND.", E_BLUE),
        ("Isolated Wire Track & 5V Supply", "4 wire zones + Finish Pad + grounded metal loop; 5V 2A–3A DC supply (NO mains on track).", RED),
    ]
    for idx, (ht, hb, hc) in enumerate(hw_grid):
        r = idx // 2
        c = idx % 2
        hx = 0.55 + c * 6.25
        hy = 1.25 + r * 1.85
        add_card(s7, hx, hy, 5.98, 1.65, fill_color=CARD_BG, border_color=hc, border_pt=1.5)
        add_text_box(s7, hx + 0.2, hy + 0.16, 5.58, 0.4, ht, font_size=16, color=hc, bold=True)
        add_text_box(s7, hx + 0.2, hy + 0.62, 5.58, 0.9, hb, font_size=13.5, color=SLATE)
    set_notes(s7,
              "Here are our major hardware modules. We specifically verified the ESP32 DevKit V1 pins to avoid boot-strapping "
              "pins and flash pins, and we include a 3.3V to 5V logic level shifter for the I2C LCD so 5V signals never reach "
              "any ESP32 GPIO pin.")

    # ------------------------------------------------------------------
    # SLIDE 8: WORKING PRINCIPLE
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    set_bg(s8)
    add_header_footer(s8, "Working Principle: Zone Detection & State Machine", "WORKING", 8)

    s8.shapes.add_picture(os.path.join(DIAGRAMS_DARK, "zone_isolation_schematic.png"),
                          Inches(0.5), Inches(1.2), width=Inches(6.05))
    s8.shapes.add_picture(os.path.join(DIAGRAMS_DARK, "game_state_machine.png"),
                          Inches(6.75), Inches(1.2), width=Inches(6.05))

    add_card(s8, 0.5, 4.45, 12.3, 2.35, fill_color=CARD_BG, border_color=CYAN, border_pt=1.4)
    add_text_box(s8, 0.75, 4.6, 11.8, 0.38, "KEY EMBEDDED LOGIC MECHANISMS", font_size=14.5, color=CYAN, bold=True)
    add_bullets(s8, 0.75, 5.05, 11.8, 1.6, [
        ("Common-GND Sensing", "Metal loop is GND; touching Zone N pulls only that zone's 3.3V INPUT_PULLUP pin LOW."),
        ("Debounce & Cooldown", "50 ms software debounce eliminates contact bounce; 1500 ms penalty cooldown prevents duplicate hits."),
        ("First-Touch Priority", "Sequential scan (Zone 1 → 4) records only the first contacted zone if adjacent zones are bridged."),
    ], font_size=13.5, space_after=6)
    set_notes(s8,
              "On the left, you can see how the grounded metal loop pulls only the contacted zone's pin LOW at a safe 3.3V. "
              "On the right is our deterministic state machine: IDLE to READY, STARTED, MISTAKE DETECTED with a brief penalty "
              "delay, FINISHED at the Finish Pad, and RESET for the next visitor.")

    # ------------------------------------------------------------------
    # SLIDE 9: SOUND AND FEEDBACK SYSTEM
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    set_bg(s9)
    add_header_footer(s9, "Sound and Multi-Sensory Feedback System", "AUDIO & UI", 9)

    audio_cards = [
        ("001.mp3", "Starting Music", CYAN,
         "Triggered on START press (READY state)\n• Upbeat 1.5–3s arcade chime\n• LCD: 'GAME READY — GO!'\n• Yellow/Green cues active"),
        ("002.mp3", "Loud Mistake Buzzer", RED,
         "Triggered on Zone 1–4 contact\n• Sharp loud buzzer alarm\n• Red LED ON + LCD shows Zone Name\n• Increments error count + 1.5s delay"),
        ("003.mp3", "Victory Fanfare", GREEN,
         "Triggered on Finish Pad touch\n• Celebratory completion music\n• Green LED ON + Timer stops\n• LCD shows Final Time & Errors"),
    ]
    for idx, (trk, ttl, col, desc) in enumerate(audio_cards):
        ax = 0.55 + idx * 4.18
        add_card(s9, ax, 1.3, 3.88, 3.85, fill_color=CARD_BG, border_color=col, border_pt=2.0)
        add_text_box(s9, ax + 0.22, 1.52, 3.44, 0.55, trk, font_size=26, color=col, bold=True)
        add_text_box(s9, ax + 0.22, 2.1, 3.44, 0.45, ttl, font_size=17, color=WHITE, bold=True)
        add_text_box(s9, ax + 0.22, 2.75, 3.44, 2.15, desc, font_size=14, color=SLATE)

    add_card(s9, 0.55, 5.4, 12.23, 1.35, fill_color=CARD_ALT, border_color=PURPLE, border_pt=1.5)
    add_text_box(s9, 0.85, 5.56, 11.6, 0.38, "DFPLAYER MINI + FAT32 microSD + 3W SPEAKER",
                 font_size=14, color=PURPLE, bold=True)
    add_text_box(s9, 0.85, 5.98, 11.6, 0.65,
                 "ESP32 drives DFPlayer Mini over UART2 (9600 baud) with a 1 kΩ protection resistor on TX2→RX, "
                 "delivering clear MP3 playback into an enclosed 3W speaker.",
                 font_size=13.5, color=SLATE)
    set_notes(s9,
              "Audio makes the game exciting for spectators. Using a DFPlayer Mini and FAT32 microSD card, 001.mp3 plays "
              "when starting, 002.mp3 blasts a loud buzzer on any wire mistake alongside the Red LED and LCD zone alert, "
              "and 003.mp3 celebrates touching the Finish Pad alongside the Green LED.")

    # ------------------------------------------------------------------
    # SLIDE 10: SYSTEM ARCHITECTURE
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    set_bg(s10)
    add_header_footer(s10, "End-to-End IoT System Architecture", "ARCHITECTURE", 10)

    add_card(s10, 0.65, 1.15, 12.0, 4.90, fill_color=CARD_BG, border_color=BORDER_BLUE, border_pt=1.4)
    add_picture_fit(s10, os.path.join(DIAGRAMS_DARK, "system_architecture.png"), 0.80, 1.25, 11.7, 4.70)

    add_card(s10, 0.65, 6.22, 12.0, 0.72, fill_color=CARD_ALT, border_color=GREEN, border_pt=1.4)
    add_text_box(s10, 0.9, 6.34, 11.5, 0.48,
                 "Edge-First Reliability: Essential gameplay (zone detection, audio, LCD, timer) runs locally on ESP32 even if Wi-Fi disconnects.",
                 font_size=13.5, color=GREEN, bold=True, align=PP_ALIGN.CENTER)
    set_notes(s10,
              "This architecture shows the full pipeline from physical track to web analytics. Notice the dashed left frame: "
              "the ESP32 handles all real-time gameplay locally, so exhibition visitors can keep playing smoothly even if "
              "venue Wi-Fi temporarily drops.")

    # ------------------------------------------------------------------
    # SLIDE 11: SOFTWARE DASHBOARD
    # ------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    set_bg(s11)
    add_header_footer(s11, "Conceptual Arcade Web Dashboard & Analytics", "DASHBOARD", 11)

    add_card(s11, 0.65, 1.12, 12.0, 4.96, fill_color=CARD_BG, border_color=BORDER_BLUE, border_pt=1.4)
    add_picture_fit(s11, os.path.join(DIAGRAMS_DARK, "dashboard_mockup.png"), 0.80, 1.22, 11.7, 4.76)

    pills11 = [
        ("Live Game Monitor", CYAN),
        ("4-Zone Chart.js Analytics", ORANGE),
        ("Leaderboard & CSV Export", GREEN),
        ("Built-in Demo Simulator", YELLOW),
    ]
    for idx, (ptxt, pcol) in enumerate(pills11):
        px = 0.65 + idx * 3.05
        pc = add_card(s11, px, 6.26, 2.88, 0.56, fill_color=CARD_BG, border_color=pcol, border_pt=1.5)
        pc.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        pp = pc.text_frame.paragraphs[0]
        pp.alignment = PP_ALIGN.CENTER
        pr = pp.add_run()
        pr.text = ptxt
        pr.font.name = "Calibri"
        pr.font.size = Pt(12)
        pr.font.bold = True
        pr.font.color.rgb = pcol
    set_notes(s11,
              "This conceptual mockup shows our planned dark-navy arcade web dashboard. It will display real SQLite database "
              "records—never fake hardcoded numbers—including live game monitoring, zone difficulty charts, player "
              "management, leaderboard, CSV export, and a clearly labelled Simulation Mode for testing without hardware.")

    # ------------------------------------------------------------------
    # SLIDE 12: TECHNOLOGY STACK
    # ------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    set_bg(s12)
    add_header_footer(s12, "Proposed Hardware & Software Technology Stack", "TECH STACK", 12)

    add_card(s12, 0.55, 1.3, 5.95, 5.45, fill_color=CARD_BG, border_color=CYAN, border_pt=1.8)
    add_text_box(s12, 0.85, 1.55, 5.35, 0.45, "EMBEDDED & HARDWARE STACK", font_size=18, color=CYAN, bold=True)
    add_bullets(s12, 0.85, 2.2, 5.35, 4.3, [
        ("Microcontroller", "ESP32 DevKit V1 (Dual-core 3.3V Wi-Fi MCU)"),
        ("Firmware Language", "Arduino C++ (Non-blocking millis() state machine)"),
        ("Audio Subsystem", "DFPlayer Mini + FAT32 microSD + 3W Speaker"),
        ("Display & Safety", "16x2 I2C LCD + BSS138 3.3V–5V Level Shifter"),
        ("Indicators & Input", "Red/Yellow/Green LEDs + Start/Reset Buttons"),
        ("Telemetry Protocol", "Wi-Fi HTTP POST (JSON payloads + heartbeat)"),
    ], font_size=14, space_after=12)

    add_card(s12, 6.83, 1.3, 5.95, 5.45, fill_color=CARD_BG, border_color=GREEN, border_pt=1.8)
    add_text_box(s12, 7.13, 1.55, 5.35, 0.45, "BACKEND & FRONTEND STACK", font_size=18, color=GREEN, bold=True)
    add_bullets(s12, 7.13, 2.2, 5.35, 4.3, [
        ("Backend Runtime", "Python 3.12+ with strict request validation"),
        ("Web Framework", "Flask REST API (Game, Player, Hardware, Export)"),
        ("Database Engine", "SQLite (players, games, mistake_events, zone_stats)"),
        ("Frontend UI", "HTML5, CSS3, Responsive Arcade Layout"),
        ("Client Logic", "Vanilla JavaScript (Fetch API live polling)"),
        ("Data Visualization", "Chart.js (Zone difficulty & daily trend charts)"),
    ], font_size=14, space_after=12)
    set_notes(s12,
              "Our technology stack pairs standard embedded engineering on the left—ESP32, Arduino C++, DFPlayer UART, "
              "and I2C LCD—with a clean Python Flask, SQLite, JavaScript, and Chart.js web stack on the right.")

    # ------------------------------------------------------------------
    # SLIDE 13: IMPLEMENTATION PLAN AND BUDGET
    # ------------------------------------------------------------------
    s13 = prs.slides.add_slide(blank)
    set_bg(s13)
    add_header_footer(s13, "Six-Week Implementation Plan & Estimated Budget", "PLAN & BUDGET", 13)

    s13.shapes.add_picture(os.path.join(DIAGRAMS_DARK, "timeline_gantt.png"),
                           Inches(0.5), Inches(1.25), width=Inches(7.35))
    add_text_box(s13, 0.5, 4.45, 7.35, 2.3,
                 "Proposed 6-Week Execution:\n"
                 "• Wk 1–2: Circuit verification, breadboard test, ESP32 local firmware & audio.\n"
                 "• Wk 3–4: Flask + SQLite API, Arcade Dashboard, Chart.js & Simulation Mode.\n"
                 "• Wk 5–6: Wi-Fi telemetry, 120×60 cm board build, calibration & testing.",
                 font_size=13.5, color=SLATE)

    add_card(s13, 8.05, 1.25, 4.73, 5.55, fill_color=CARD_BG, border_color=YELLOW, border_pt=1.6)
    add_text_box(s13, 8.28, 1.45, 4.28, 0.45, "ESTIMATED BUDGET (INR)", font_size=17, color=YELLOW, bold=True)
    add_text_box(s13, 8.28, 1.9, 4.28, 0.32, "(Preliminary Estimates — Verify Before Purchase)",
                 font_size=11, color=MUTED)
    budget_txt = (
        "Core Electronics:         ₹ 1,260 – ₹ 1,830\n"
        "LEDs, Buttons & Loop:     ₹   355 – ₹   670\n"
        "Board & Construction:     ₹   700 – ₹ 1,300\n"
        "Wires & Resistors:        ₹   200 – ₹   350\n"
        "5V Regulated Supply:      ₹   200 – ₹   350\n"
        "Contingency (Spares):     ₹   350 – ₹   550\n"
        "──────────────────────────────────────\n"
        "Estimated Core Total:     ₹ 3,065 – ₹ 5,050\n"
        "Optional Upgrades:        ₹   270 – ₹ 1,440"
    )
    add_text_box(s13, 8.28, 2.4, 4.3, 4.1, budget_txt, font_size=13, color=WHITE)
    set_notes(s13,
              "The project is planned over six manageable weeks: two weeks for embedded circuit and firmware, two weeks "
              "for Flask and the web dashboard, and two weeks for physical board construction and full testing. The "
              "estimated core budget is approximately 3,065 to 5,050 INR, pending vendor price verification.")

    # ------------------------------------------------------------------
    # SLIDE 14: EXPECTED OUTCOMES AND FUTURE SCOPE
    # ------------------------------------------------------------------
    s14 = prs.slides.add_slide(blank)
    set_bg(s14)
    add_header_footer(s14, "Expected Outcomes & Future Enhancements", "OUTCOMES", 14)

    add_card(s14, 0.55, 1.3, 5.95, 5.45, fill_color=CARD_BG, border_color=GREEN, border_pt=1.8)
    add_text_box(s14, 0.85, 1.55, 5.35, 0.45, "EXPECTED OUTCOMES (PROPOSED)", font_size=18, color=GREEN, bold=True)
    add_bullets(s14, 0.85, 2.2, 5.35, 4.3, [
        ("Accurate Zone Pinpointing", "Reliable detection across 4 isolated zones + Finish Pad."),
        ("Engaging Arcade Experience", "Synchronized MP3 sound, LCD zone alerts, and LEDs."),
        ("Real Data Analytics", "Completion times, success %, hardest zone & leaderboards."),
        ("Offline Resilience", "Continuous local gameplay during Wi-Fi interruptions."),
        ("Pre-Hardware Testability", "Software simulation mode validates APIs before assembly."),
    ], font_size=14, space_after=12)

    add_card(s14, 6.83, 1.3, 5.95, 5.45, fill_color=CARD_BG, border_color=CYAN, border_pt=1.8)
    add_text_box(s14, 7.13, 1.55, 5.35, 0.45, "FUTURE ENHANCEMENTS", font_size=18, color=CYAN, bold=True)
    add_bullets(s14, 7.13, 2.2, 5.35, 4.3, [
        ("Difficulty Tiers", "Interchangeable loop sizes for Easy / Medium / Hard modes."),
        ("Multiplayer Racing", "Dual side-by-side tracks competing on one live scoreboard."),
        ("Touchless Sensors", "Optical/capacitive near-miss proximity warnings."),
        ("Auto Player ID", "RFID card or QR badge tap for instant visitor check-in."),
        ("Mobile Dashboard", "Responsive PWA view for visitor phone scorecards."),
    ], font_size=14, space_after=12)
    set_notes(s14,
              "Once built and tested, the system is expected to demonstrate accurate four-zone sensing, rich MP3 and LCD "
              "feedback, live analytics, and offline resilience. In the future, it can expand to multiplayer tracks, "
              "RFID player check-in, difficulty tiers, and touchless proximity warnings.")

    # ------------------------------------------------------------------
    # SLIDE 15: CONCLUSION
    # ------------------------------------------------------------------
    s15 = prs.slides.add_slide(blank)
    set_bg(s15)
    add_header_footer(s15, "Conclusion", "CONCLUSION", 15)

    add_card(s15, 0.85, 1.45, 11.63, 3.3, fill_color=CARD_BG, border_color=CYAN, border_pt=1.8)
    add_text_box(s15, 1.2, 1.7, 10.9, 0.45, "SUMMARY OF PROPOSED PROJECT", font_size=18, color=CYAN, bold=True)
    add_bullets(s15, 1.2, 2.25, 10.9, 2.3, [
        "Transforms a classic Buzz Wire apparatus into a multi-zone IoT smart arcade platform.",
        "Combines safe 3.3V ESP32 sensing, DFPlayer audio, LCD feedback, and Flask + SQLite web analytics.",
        "Delivers practical engineering depth across embedded C++, circuit isolation, REST APIs, and UX design.",
        "Ready to move from approved proposal into Phase 2–8 implementation and testing.",
    ], font_size=15, space_after=10)

    add_card(s15, 2.5, 5.1, 8.33, 1.55, fill_color=CARD_ALT, border_color=GREEN, border_pt=1.6)
    add_text_box(s15, 2.7, 5.28, 7.93, 0.55, "THANK YOU FOR YOUR TIME & EVALUATION",
                 font_size=22, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text_box(s15, 2.7, 5.9, 7.93, 0.45,
                 "Questions & Faculty Feedback Welcome  •  [Student Name Placeholder]",
                 font_size=14, color=GREEN, align=PP_ALIGN.CENTER)
    set_notes(s15,
              "In conclusion, the Smart Buzz Wire Challenge System bridges playful physical interaction with real-world "
              "embedded engineering, IoT telemetry, and web analytics. Thank you for reviewing our proposal. I welcome "
              "your questions and feedback.")

    prs.save(OUT_PATH)
    print("Generated:", OUT_PATH)


if __name__ == "__main__":
    build_deck()
