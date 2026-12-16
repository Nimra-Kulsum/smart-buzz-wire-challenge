"""
Builds supporting academic deliverables in the main project directory:
1. Project_Speaker_Script.docx (Slide-by-slide 8-10 min beginner presentation script + Viva Q&A)
2. Project_Component_Checklist.docx (Printable procurement & pre-assembly verification checklist)
3. Project_Documentation_Readme.txt (Quick-start guide for opening, editing placeholders, PDF export & presenting)
"""

import os
from docx import Document
from docx.shared import Inches, Mm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
NAVY = RGBColor(15, 41, 74)
BLUE = RGBColor(30, 64, 175)
TEXT_DARK = RGBColor(30, 41, 59)
MUTED = RGBColor(100, 116, 139)


def _setup_a4(doc, header_text):
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.top_margin = Mm(20)
    sec.bottom_margin = Mm(20)
    sec.left_margin = Mm(20)
    sec.right_margin = Mm(20)
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hp.add_run(header_text)
    hr.font.name = "Calibri"
    hr.font.size = Pt(8.5)
    hr.font.color.rgb = MUTED


def _h1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = NAVY
    return p


def _body(doc, text, bold_prefix=None, space_after=5):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Calibri"
        rb.font.size = Pt(10.8)
        rb.font.bold = True
        rb.font.color.rgb = BLUE
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.8)
    r.font.color.rgb = TEXT_DARK
    return p


def _table(doc, headers, rows, widths):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:color="0F294A"/>'
        '<w:bottom w:val="single" w:sz="8" w:color="0F294A"/>'
        '<w:left w:val="single" w:sz="4" w:color="CBD5E1"/>'
        '<w:right w:val="single" w:sz="4" w:color="CBD5E1"/>'
        '<w:insideH w:val="single" w:sz="4" w:color="CBD5E1"/>'
        '<w:insideV w:val="single" w:sz="4" w:color="CBD5E1"/>'
        '</w:tblBorders>'
    ))
    hdr = t.rows[0]
    hdr._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for i, h in enumerate(headers):
        c = hdr.cells[i]
        c.width = Inches(widths[i])
        c._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="0F294A"/>'))
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.font.name = "Calibri"
        r.font.size = Pt(10)
        r.font.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)
    for r_i, row_vals in enumerate(rows):
        row = t.rows[r_i + 1]
        row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        fill = "F8FAFC" if r_i % 2 == 1 else "FFFFFF"
        for c_i, v in enumerate(row_vals):
            c = row.cells[c_i]
            c.width = Inches(widths[c_i])
            c.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            c._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill}"/>'))
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            r = p.add_run(v)
            r.font.name = "Calibri"
            r.font.size = Pt(9.8)
            r.font.color.rgb = TEXT_DARK
    doc.add_paragraph()


def build_speaker_script():
    doc = Document()
    _setup_a4(doc, "SMART BUZZ WIRE CHALLENGE SYSTEM  |  PRESENTER SPEAKER SCRIPT")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("PROJECT PRESENTATION SPEAKER SCRIPT (8–10 MINUTES)\n")
    r.font.name = "Calibri"
    r.font.size = Pt(18)
    r.font.bold = True
    r.font.color.rgb = NAVY
    r2 = p.add_run("Smart Buzz Wire Challenge System  •  Slide-by-Slide Guide for Faculty Review")
    r2.font.name = "Calibri"
    r2.font.size = Pt(11.5)
    r2.font.italic = True
    r2.font.color.rgb = BLUE

    _body(
        doc,
        "Read each section naturally rather than memorizing word for word. Target about 35–45 seconds per slide "
        "so your full 15-slide presentation finishes comfortably in 8 to 10 minutes. Remember to remind faculty "
        "if asked that the project is currently at the proposal stage and physical assembly is planned across Weeks 1–6."
    )

    slides_script = [
        ("Slide 1 – Title (0:00 – 0:30)",
         "Good morning respected faculty members. I am [Your Name], Register Number [Your Number], from the "
         "Department of [Your Department]. Today I am presenting our project proposal titled 'Smart Buzz Wire "
         "Challenge System: An Interactive Multi-Zone Steady-Hand Game Using ESP32, IoT and Web-Based Analytics.'"),
        ("Slide 2 – Introduction (0:30 – 1:10)",
         "Most of us have seen a classic Buzz Wire game where you guide a metal loop along a bent wire without "
         "touching it. Because the rules are instantly obvious, it draws big crowds at college exhibitions. Our "
         "proposal upgrades this simple game into an interactive IoT platform with multi-zone tracking, MP3 sound, "
         "an LCD display, and a live analytics dashboard."),
        ("Slide 3 – Problem Statement (1:10 – 1:50)",
         "Why upgrade it? A traditional buzz wire has five clear limitations: it only uses one continuous wire, "
         "so it cannot tell where a player made a mistake; it saves zero player records; it produces no analytics "
         "on which part is hardest; and a plain buzzer gives very limited feedback."),
        ("Slide 4 – Proposed Solution (1:50 – 2:35)",
         "Our proposed Smart Buzz Wire Challenge System solves all five issues using four pillars: four "
         "electrically isolated track zones plus a dedicated Finish Pad, rich MP3 and LED/LCD feedback, an "
         "ESP32 controller that keeps working locally even if Wi-Fi drops, and a Flask + SQLite web dashboard."),
        ("Slide 5 – Game Demonstration Concept (2:35 – 3:20)",
         "Here is the physical concept on a suggested 120 by 60 cm tabletop board. A visitor stands in front, "
         "presses the green START button, hears starting music, and guides the loop from left to right. Any hit "
         "alerts the exact zone and increments mistakes; touching the Finish Pad ends the timer and saves their score."),
        ("Slide 6 – Four-Zone Track Design (3:20 – 4:05)",
         "We divide the track into four progressive difficulty zones: Zone 1 Easy Curve, Zone 2 Sharp Corner, "
         "Zone 3 Narrow Zig-Zag, and Zone 4 Final Challenge. Notice that tape alone cannot isolate a metal wire, "
         "so we physically cut the track into four pieces separated by insulating spacers, ending at a separate "
         "Finish Pad on GPIO 27."),
        ("Slide 7 – Hardware Components (4:05 – 4:50)",
         "Our main brain is the ESP32 DevKit V1. We carefully selected safe GPIO pins avoiding all boot-strapping "
         "and flash pins. We also include a DFPlayer Mini with microSD and a 3W speaker, a 16x2 I2C LCD protected "
         "by a 3.3V-to-5V logic level shifter, Red/Yellow/Green LEDs, Start/Reset buttons, and a regulated 5V DC supply."),
        ("Slide 8 – Working Principle (4:50 – 5:35)",
         "Electrically, the handheld metal loop is wired to GND, while each zone sits at 3.3V using INPUT_PULLUP. "
         "Touching Zone 2 pulls only GPIO 33 LOW. Software debouncing prevents multiple counts from a single bounce, "
         "and our state machine smoothly cycles through IDLE, READY, STARTED, MISTAKE DETECTED, FINISHED, and RESET."),
        ("Slide 9 – Sound and Feedback System (5:35 – 6:15)",
         "For arcade excitement, the DFPlayer Mini plays three tracks from a FAT32 microSD card: 001.mp3 for start "
         "music, 002.mp3 for a loud buzzer paired with the Red LED and LCD zone name, and 003.mp3 for victory "
         "fanfare paired with the Green LED."),
        ("Slide 10 – System Architecture (6:15 – 6:55)",
         "This diagram shows our end-to-end flow. Hardware sensing and local feedback sit inside the dashed box on "
         "the left—meaning the game works 100% locally even offline. When Wi-Fi is available, the ESP32 posts JSON "
         "events to our Flask REST API, which stores them in SQLite for the web dashboard."),
        ("Slide 11 – Software Dashboard (6:55 – 7:35)",
         "This is our conceptual dark-navy arcade dashboard. It will show real database records: average completion "
         "time, success rate, total mistakes, hardest zone charts via Chart.js, live game status, a leaderboard, "
         "CSV export, and a clearly labelled Demo Simulator for testing without hardware."),
        ("Slide 12 – Technology Stack (7:35 – 8:05)",
         "To summarize our stack: Arduino C++ on ESP32 for hardware sensing and Wi-Fi HTTP calls, paired with "
         "Python, Flask, SQLite, HTML5, CSS3, JavaScript, and Chart.js on the web side."),
        ("Slide 13 – Implementation Plan & Budget (8:05 – 8:40)",
         "We have planned a realistic six-week build schedule covering breadboard verification, firmware, Flask "
         "backend, dashboard, physical board assembly, and testing. Our preliminary core budget estimate is roughly "
         "3,065 to 5,050 INR, subject to vendor verification."),
        ("Slide 14 – Expected Outcomes & Future Scope (8:40 – 9:15)",
         "Once built and tested, we expect accurate zone-wise mistake tracking, responsive audio-visual feedback, "
         "and real-time exhibition analytics. In the future, we can add difficulty modes, dual-track multiplayer, "
         "or RFID badge check-in."),
        ("Slide 15 – Conclusion (9:15 – 9:45)",
         "In conclusion, the Smart Buzz Wire Challenge System brings together embedded hardware, safe low-voltage "
         "circuit design, and modern web analytics in an engaging exhibition project. Thank you—I am happy to "
         "answer any questions."),
    ]
    for title, text in slides_script:
        _h1(doc, title)
        _body(doc, text)

    _h1(doc, "Quick Faculty Viva Q&A Preparation")
    qa_rows = [
        ["Why not just wrap insulating tape over one wire?",
         "Tape only covers the outside; electricity still conducts continuously inside the metal wire, so all zones would trigger together. Cutting the wire and inserting non-conductive spacers guarantees true electrical isolation."],
        ["Is the metal track safe for visitors to touch?",
         "Yes. Mains AC is never connected to the track. Only safe 3.3V logic at under 1 mA flows when the grounded loop touches a zone."],
        ["What happens if Wi-Fi goes down during the exhibition?",
         "The ESP32 handles timer, zone detection, MP3 audio, LEDs, and LCD locally, so visitors can keep playing without interruption."],
        ["Why use a separate Finish Pad?",
         "Reaching the end of Zone 4 wire can bounce or be ambiguous. A dedicated Finish Pad on GPIO 27 gives a clean, unmistakable completion signal."],
        ["Have you assembled and tested the hardware yet?",
         "No—this is a proposal-stage submission. Hardware assembly and testing will follow our 6-week implementation plan."],
    ]
    _table(doc, ["Likely Faculty Question", "Clear Beginner Answer"], qa_rows, [2.4, 4.1])

    out = os.path.join(ROOT_DIR, "Project_Speaker_Script.docx")
    doc.save(out)
    print("Generated:", out)


def build_component_checklist():
    doc = Document()
    _setup_a4(doc, "SMART BUZZ WIRE CHALLENGE SYSTEM  |  HARDWARE COMPONENT CHECKLIST")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("HARDWARE PROCUREMENT & PRE-ASSEMBLY CHECKLIST\n")
    r.font.name = "Calibri"
    r.font.size = Pt(17)
    r.font.bold = True
    r.font.color.rgb = NAVY
    r2 = p.add_run("All prices are preliminary INR estimates — verify vendor pricing before purchasing.")
    r2.font.name = "Calibri"
    r2.font.size = Pt(10.5)
    r2.font.italic = True
    r2.font.color.rgb = MUTED

    _h1(doc, "1. Essential Electronics & Audio Components")
    ess_rows = [
        ["[  ]", "ESP32 DevKit V1 (30-pin)", "1", "Verify USB-UART driver (CP2102/CH340)", "400 – 550"],
        ["[  ]", "DFPlayer Mini MP3 Module", "1", "Check microSD slot & UART pins", "150 – 220"],
        ["[  ]", "microSD Card (4–16 GB)", "1", "Format FAT32; add 001/002/003.mp3", "250 – 350"],
        ["[  ]", "3W Speaker (4Ω or 8Ω)", "1", "Enclosed mini speaker recommended", "100 – 180"],
        ["[  ]", "16x2 I2C LCD (PCF8574)", "1", "Verify I2C address (0x27 or 0x3F)", "180 – 250"],
        ["[  ]", "4-Channel BSS138 Level Shifter", "1", "Mandatory for 3.3V ESP32 <-> 5V LCD", "40 – 80"],
        ["[  ]", "5mm LEDs (Red, Yellow, Green)", "3+", "Buy spares (2 each)", "15 – 30"],
        ["[  ]", "Push Buttons (START & RESET)", "2", "Momentary normally-open (NO) switches", "60 – 140"],
        ["[  ]", "Resistors (220Ω/330Ω & 1kΩ)", "Pack", "220Ω for LEDs; 1kΩ for DFPlayer RX", "30 – 60"],
        ["[  ]", "Regulated 5V 2A–3A DC Adapter", "1", "Stable regulated 5V output + DC jack", "200 – 350"],
    ]
    _table(doc, ["Got?", "Component", "Qty", "Pre-Assembly Check", "Est. INR"], ess_rows, [0.5, 1.9, 0.45, 2.55, 1.1])

    _h1(doc, "2. Track, Loop, Wiring & Physical Board Materials")
    mech_rows = [
        ["[  ]", "Thick Conductive Track Wire", "2–3 m", "8–10 AWG copper/GI wire (4 segments)", "200 – 350"],
        ["[  ]", "Metal Loop + Insulated Handle", "1", "25–30 mm loop + flexible GND wire", "80 – 150"],
        ["[  ]", "Finish Contact Plate", "1", "Small brass/copper plate on insulator", "30 – 60"],
        ["[  ]", "Insulating Couplers / Spacers", "10+", "Nylon/acrylic spacers for zone gaps", "80 – 150"],
        ["[  ]", "Jumper Wires, Screw Terminals & Perfboard", "Set", "Male/female jumpers + terminal blocks", "150 – 280"],
        ["[  ]", "Baseboard (~120 × 60 cm suggested)", "1", "Plywood/MDF/acrylic + matte finish", "600 – 1,100"],
    ]
    _table(doc, ["Got?", "Material", "Qty", "Notes", "Est. INR"], mech_rows, [0.5, 2.0, 0.55, 2.35, 1.1])

    _h1(doc, "3. Optional Enhancements")
    opt_rows = [
        ["[  ]", "10kΩ Pull-up Resistors", "5", "Extra noise immunity on long track wires", "20 – 40"],
        ["[  ]", "Illuminated Arcade Buttons", "2", "30 mm / 60 mm exhibition push buttons", "250 – 400"],
        ["[  ]", "Protective Acrylic Cover / Box", "1", "Neat housing for ESP32 & wiring bay", "500 – 1,000"],
    ]
    _table(doc, ["Got?", "Optional Item", "Qty", "Benefit", "Est. INR"], opt_rows, [0.5, 2.0, 0.45, 2.45, 1.1])

    out = os.path.join(ROOT_DIR, "Project_Component_Checklist.docx")
    doc.save(out)
    print("Generated:", out)


def build_readme_txt():
    content = """========================================================================
SMART BUZZ WIRE CHALLENGE SYSTEM — ACADEMIC DELIVERABLES GUIDE
========================================================================

1. GENERATED FILES IN THIS DIRECTORY
------------------------------------------------------------------------
Location: C:\\Users\\0011TU\\.gemini\\antigravity\\scratch\\smart-buzz-wire-challenge

- Smart_Buzz_Wire_Project_Proposal.docx
    Complete 28-chapter academic Word proposal (A4 format, TOC, tables,
    captioned diagrams, budget in INR, 6-week plan, references).

- Smart_Buzz_Wire_Project_Presentation.pptx
    15-slide editable dark-navy PowerPoint deck with custom visuals and
    speaker notes inside every slide.

- Project_Speaker_Script.docx
    Slide-by-slide 8-10 minute spoken script + likely faculty viva Q&A.

- Project_Component_Checklist.docx
    Printable checklist for buying and checking all parts before assembly.

- Project_Documentation_Readme.txt
    This quick-reference guide.

2. HOW TO OPEN THE FILES
------------------------------------------------------------------------
- Double-click "Smart_Buzz_Wire_Project_Proposal.docx" to open in
  Microsoft Word (or LibreOffice Writer / Google Docs).
- Double-click "Smart_Buzz_Wire_Project_Presentation.pptx" to open in
  Microsoft PowerPoint (or LibreOffice Impress).

3. HOW TO EDIT YOUR PERSONAL & COLLEGE DETAILS
------------------------------------------------------------------------
In Smart_Buzz_Wire_Project_Proposal.docx:
  1. On Page 1 (Cover Page), replace every bracketed placeholder:
     - [COLLEGE NAME PLACEHOLDER]
     - [DEPARTMENT NAME PLACEHOLDER]
     - [Enter Student Full Name]
     - [Enter University Register Number]
     - [Enter Department...]
     - [Enter Full College Name]
     - [Enter Academic Year...]
     - [Enter Faculty Guide / HOD Name & Designation]
  2. Double-click the page footer on Page 2 and replace:
     - [Department Name Placeholder] | [College Name Placeholder]
  3. Refresh the Table of Contents page numbers:
     - Click on the Table of Contents on Page 2 -> right-click ->
       "Update Field" -> "Update entire table" (or press Ctrl+A then F9).

In Smart_Buzz_Wire_Project_Presentation.pptx:
  1. On Slide 1, click inside the Candidate & Institutional Details card
     and replace the bracketed placeholders with your details.
  2. On Slide 15, replace [Student Name Placeholder] with your name.

4. HOW TO EXPORT THE WORD DOCUMENT AS PDF
------------------------------------------------------------------------
In Microsoft Word:
  1. Open Smart_Buzz_Wire_Project_Proposal.docx and update the TOC (F9).
  2. Click File -> Save As (or Export -> Create PDF/XPS).
  3. Choose "PDF (*.pdf)" from the format dropdown and click Save.

5. HOW TO PRESENT THE POWERPOINT (8-10 MINUTES)
------------------------------------------------------------------------
  1. Open Smart_Buzz_Wire_Project_Presentation.pptx.
  2. Use Presenter View (Slide Show -> Use Presenter View) on dual screens
     so you can read the built-in speaker notes while faculty sees only
     the slides, OR print Project_Speaker_Script.docx for reference.
  3. Aim for ~35-45 seconds per slide (15 slides total = ~9 minutes).
========================================================================
"""
    out = os.path.join(ROOT_DIR, "Project_Documentation_Readme.txt")
    with open(out, "w", encoding="utf-8") as f:
        f.write(content)
    print("Generated:", out)


if __name__ == "__main__":
    build_speaker_script()
    build_component_checklist()
    build_readme_txt()
