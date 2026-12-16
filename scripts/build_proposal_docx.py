"""
Builds Deliverable 1: Smart_Buzz_Wire_Project_Proposal.docx
Professional A4 academic project proposal with all 28 required chapters,
formal tables, captioned diagrams, TOC field, page numbering, and placeholders.
"""

import os
from docx import Document
from docx.shared import Inches, Mm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DIAGRAMS_LIGHT = os.path.join(ROOT_DIR, "docs", "diagrams", "light")
OUT_PATH = os.path.join(ROOT_DIR, "Smart_Buzz_Wire_Project_Proposal.docx")

NAVY = RGBColor(15, 41, 74)       # #0F294A
BLUE = RGBColor(30, 64, 175)      # #1E40AF
TEXT_DARK = RGBColor(30, 41, 59)  # #1E293B
MUTED = RGBColor(100, 116, 139)   # #64748B


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=90, bottom=90, left=130, right=130):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="CBD5E1"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="0F294A"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def add_field(run, field_str):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin" w:dirty="true"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> %s </w:instrText>' % (nsdecls("w"), field_str))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def add_heading_1(doc, text):
    p = doc.add_paragraph()
    p.style = doc.styles["Heading 1"]
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(15)
    r.font.bold = True
    r.font.color.rgb = NAVY
    # Bottom rule under H1
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="4" w:color="0F294A"/></w:pBdr>')
    pPr.append(pBdr)
    return p


def add_heading_2(doc, text):
    p = doc.add_paragraph()
    p.style = doc.styles["Heading 2"]
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(12.5)
    r.font.bold = True
    r.font.color.rgb = BLUE
    return p


def add_body(doc, text, bold_prefix=None, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Calibri"
        rb.font.size = Pt(11)
        rb.font.bold = True
        rb.font.color.rgb = TEXT_DARK
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.color.rgb = TEXT_DARK
    return p


def add_bullet(doc, text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Calibri"
        rb.font.size = Pt(10.8)
        rb.font.bold = True
        rb.font.color.rgb = TEXT_DARK
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.8)
    r.font.color.rgb = TEXT_DARK
    return p


def add_styled_table(doc, headers, rows, col_widths):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)

    # Header row
    hdr_row = table.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    for idx, text in enumerate(headers):
        cell = hdr_row.cells[idx]
        cell.width = Inches(col_widths[idx])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "0F294A")
        set_cell_margins(cell, top=100, bottom=100, left=110, right=110)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(10)
        r.font.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)

    # Data rows
    for r_idx, row_data in enumerate(rows):
        row = table.rows[r_idx + 1]
        rPr = row._tr.get_or_add_trPr()
        rPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.width = Inches(col_widths[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=80, bottom=80, left=110, right=110)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(9.8)
            r.font.color.rgb = TEXT_DARK
            if c_idx == 0:
                r.font.bold = True

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)
    return table


def add_diagram(doc, filename, caption, width_in=6.1):
    path = os.path.join(DIAGRAMS_LIGHT, filename)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Inches(width_in))

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(8)
    r = cap.add_run(caption)
    r.font.name = "Calibri"
    r.font.size = Pt(9.5)
    r.font.italic = True
    r.font.color.rgb = MUTED


def configure_page_setup(doc):
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.top_margin = Mm(22)
    section.bottom_margin = Mm(22)
    section.left_margin = Mm(22)
    section.right_margin = Mm(22)
    section.different_first_page_header_footer = True

    # Normal style
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = TEXT_DARK

    # Header (pages 2+)
    hdr = section.header
    hp = hdr.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hp.add_run("SMART BUZZ WIRE CHALLENGE SYSTEM  |  ACADEMIC PROJECT PROPOSAL")
    hr.font.name = "Calibri"
    hr.font.size = Pt(8.5)
    hr.font.color.rgb = MUTED

    # Footer (pages 2+)
    ftr = section.footer
    fp = ftr.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fr_left = fp.add_run("[Department Name Placeholder]  |  [College Name Placeholder]          Page ")
    fr_left.font.name = "Calibri"
    fr_left.font.size = Pt(8.5)
    fr_left.font.color.rgb = MUTED

    r_pg = fp.add_run()
    r_pg.font.name = "Calibri"
    r_pg.font.size = Pt(8.5)
    r_pg.font.color.rgb = MUTED
    add_field(r_pg, "PAGE")

    fr_mid = fp.add_run(" of ")
    fr_mid.font.name = "Calibri"
    fr_mid.font.size = Pt(8.5)
    fr_mid.font.color.rgb = MUTED

    r_num = fp.add_run()
    r_num.font.name = "Calibri"
    r_num.font.size = Pt(8.5)
    r_num.font.color.rgb = MUTED
    add_field(r_num, "NUMPAGES")


def build_cover_page(doc):
    # Top banner accent
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_top.paragraph_format.space_before = Pt(18)
    p_top.paragraph_format.space_after = Pt(6)
    r0 = p_top.add_run("ACADEMIC PROJECT PROPOSAL")
    r0.font.name = "Calibri"
    r0.font.size = Pt(12)
    r0.font.bold = True
    r0.font.color.rgb = BLUE

    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_after = Pt(24)
    ri = p_inst.add_run("[COLLEGE NAME PLACEHOLDER]\n[DEPARTMENT NAME PLACEHOLDER]")
    ri.font.name = "Calibri"
    ri.font.size = Pt(13)
    ri.font.bold = True
    ri.font.color.rgb = TEXT_DARK

    # Title block
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(12)
    p_title.paragraph_format.space_after = Pt(8)
    rt = p_title.add_run("SMART BUZZ WIRE CHALLENGE SYSTEM")
    rt.font.name = "Calibri"
    rt.font.size = Pt(24)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(22)
    rs = p_sub.add_run("An Interactive Multi-Zone Steady-Hand Game Using ESP32, IoT and Web-Based Analytics")
    rs.font.name = "Calibri"
    rs.font.size = Pt(13.5)
    rs.font.italic = True
    rs.font.color.rgb = BLUE

    # Status pill
    p_stat = doc.add_paragraph()
    p_stat.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_stat.paragraph_format.space_after = Pt(26)
    r_st = p_stat.add_run("Document Status: Project Proposal & Architecture Specification (Pre-Assembly Stage)")
    r_st.font.name = "Calibri"
    r_st.font.size = Pt(10.5)
    r_st.font.bold = True
    r_st.font.color.rgb = MUTED

    # Metadata placeholder table
    meta_rows = [
        ["Student Name", "[Enter Student Full Name]"],
        ["Register / Roll Number", "[Enter University Register Number]"],
        ["Department", "[Enter Department, e.g., B.E. / B.Tech CSE / ECE / IoT]"],
        ["College / Institution", "[Enter Full College Name]"],
        ["Academic Year", "[Enter Academic Year, e.g., 2026–2027]"],
        ["Submitted To", "[Enter Faculty Guide / HOD Name & Designation]"],
    ]
    add_styled_table(doc, ["Project Submission Field", "Candidate / Institutional Details (Placeholder)"],
                     meta_rows, [2.4, 3.87])

    p_note = doc.add_paragraph()
    p_note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_note.paragraph_format.space_before = Pt(24)
    rn = p_note.add_run(
        "Note to Reviewer: All personal and institutional details above are intentionally formatted as placeholders.\n"
        "Hardware dimensions, component prices, and evaluation metrics in this proposal represent planned estimates."
    )
    rn.font.name = "Calibri"
    rn.font.size = Pt(9.5)
    rn.font.italic = True
    rn.font.color.rgb = MUTED

    doc.add_page_break()


def build_toc_page(doc):
    add_heading_1(doc, "TABLE OF CONTENTS")
    add_body(
        doc,
        "In Microsoft Word, right-click the table of contents field below and select 'Update Field' "
        "(or press Ctrl+A followed by F9) to populate exact page numbers after editing your personal details.",
        space_after=8,
    )

    p_toc = doc.add_paragraph()
    r_toc = p_toc.add_run()
    add_field(r_toc, 'TOC \\o "1-2" \\h \\z \\u')

    add_heading_2(doc, "Chapter Structure Overview")
    chapters_overview = [
        ["1", "Cover Page", "15", "Circuit Design and Connections"],
        ["2", "Abstract", "16", "Software System Design"],
        ["3", "Introduction", "17", "Dashboard Modules"],
        ["4", "Problem Statement", "18", "Database Design"],
        ["5", "Project Objectives", "19", "Implementation Methodology"],
        ["6", "Proposed System", "20", "Testing and Evaluation"],
        ["7", "Existing System vs Proposed System", "21", "Estimated Project Budget"],
        ["8", "Hardware Requirements", "22", "Project Development Timeline"],
        ["9", "Software Requirements", "23", "Expected Outcomes"],
        ["10", "Physical Model Design", "24", "Advantages and Applications"],
        ["11", "Four-Zone Touch Detection Mechanism", "25", "Limitations"],
        ["12", "Game Working Principle", "26", "Future Enhancements"],
        ["13", "Sound System", "27", "Conclusion"],
        ["14", "System Architecture", "28", "References"],
    ]
    add_styled_table(doc, ["Ch.", "Chapter Title", "Ch.", "Chapter Title"],
                     chapters_overview, [0.45, 2.68, 0.45, 2.69])
    doc.add_page_break()


def build_proposal():
    doc = Document()
    configure_page_setup(doc)

    # 1. COVER PAGE
    build_cover_page(doc)

    # TABLE OF CONTENTS
    build_toc_page(doc)

    # 2. ABSTRACT (~245 words)
    add_heading_1(doc, "2. ABSTRACT")
    add_body(
        doc,
        "Conventional buzz wire steady-hand games are popular attraction pieces at college exhibitions and "
        "public science fairs, yet they remain electrically simplistic: a single continuous wire triggers an "
        "undifferentiated buzzer whenever touched, offering no record of where mistakes occurred, how long a "
        "player took, or how visitors performed overall. The Smart Buzz Wire Challenge System is proposed to "
        "transform this classic mechanical game into an interactive, exhibition-ready Internet of Things (IoT) "
        "experience backed by real-time web analytics."
    )
    add_body(
        doc,
        "Under the proposed design, the physical conductive track will be divided into four electrically isolated "
        "difficulty sections—Zone 1 (Easy Curve), Zone 2 (Sharp Corner), Zone 3 (Narrow Zig-Zag), and Zone 4 "
        "(Final Challenge)—paired with a separate Finish Pad. An ESP32 DevKit V1 microcontroller will sense "
        "contact on each isolated zone via safe 3.3V internal pull-up inputs using the handheld metal loop as "
        "a common ground reference. Upon contact, the ESP32 will identify the exact zone, play a loud buzzing "
        "MP3 sound through a DFPlayer Mini and 3W speaker, illuminate a red LED, display the zone name on a "
        "16x2 I2C LCD, and enforce a brief penalty delay before allowing play to continue. Completion will be "
        "verified by the Finish Pad, triggering victory music, a green LED, and final timing storage."
    )
    add_body(
        doc,
        "Locally managed gameplay ensures uninterrupted operation even if Wi-Fi becomes unavailable. When "
        "connected, the ESP32 will transmit structured game events over HTTP/JSON to a Python Flask REST API "
        "backed by SQLite. A responsive web dashboard built with HTML5, CSS3, JavaScript, and Chart.js will "
        "present live game monitoring, zone difficulty analytics, player leaderboards, CSV exports, and a "
        "software simulation mode for pre-hardware testing. The expected outcome is an engaging, data-driven "
        "exhibition demonstrator combining embedded sensing with full-stack analytics."
    )

    # 3. INTRODUCTION
    add_heading_1(doc, "3. INTRODUCTION")
    add_body(
        doc,
        "A Buzz Wire Game is a classic test of hand-eye coordination and fine motor control in which a "
        "participant guides a handheld metal loop along a twisted, rigid conductive wire without allowing the "
        "loop to touch the track. Because the rules are understood intuitively within seconds, buzz wire "
        "stations consistently attract high visitor footfall at college technical fests, engineering open "
        "houses, STEM workshops, and department exhibitions."
    )
    add_body(
        doc,
        "Despite its enduring appeal, the standard analog buzz wire apparatus provides minimal feedback and "
        "zero digital memory. Modern academic exhibitions increasingly expect interactive systems that showcase "
        "embedded systems engineering alongside real-time software analytics. By upgrading the track with an "
        "ESP32 microcontroller, multi-zone segmentation, MP3 audio effects, an LCD status display, and a live "
        "web dashboard, the proposed Smart Buzz Wire Challenge System turns a passive novelty into a "
        "competitive, measurable, and visually compelling IoT demonstration."
    )

    # 4. PROBLEM STATEMENT
    add_heading_1(doc, "4. PROBLEM STATEMENT")
    add_body(doc, "Traditional buzz wire games suffer from five key technical and experiential limitations:")
    add_bullet(doc, "A single continuous wire can only register a binary touch/no-touch event without differentiating track sections.", "Basic Touch Detection: ")
    add_bullet(doc, "Organizers and players cannot determine which bend or obstacle caused the highest number of errors.", "No Exact Mistake Location: ")
    add_bullet(doc, "Completion time and total mistakes vanish the moment a visitor walks away, preventing fair rankings.", "No Player Performance Records: ")
    add_bullet(doc, "Without a database or reporting engine, exhibitions cannot track success rates, average duration, or daily turnout.", "No Detailed Analytics: ")
    add_bullet(doc, "A raw piezoelectric buzzer lacks distinct start chimes, victory fanfare, live status messages, or visual zone indicators.", "Limited Interactive Feedback: ")
    add_body(
        doc,
        "The proposed system directly addresses every limitation by isolating four distinct track zones on "
        "separate ESP32 inputs, adding a dedicated Finish Pad for exact timing, integrating DFPlayer MP3 audio "
        "with LCD and LED indicators, and streaming game telemetry to a Flask + SQLite analytics dashboard."
    )

    # 5. PROJECT OBJECTIVES
    add_heading_1(doc, "5. PROJECT OBJECTIVES")
    add_heading_2(doc, "5.1 Primary Objectives")
    add_bullet(doc, "Design and construct a large tabletop four-zone buzz wire track with reliable electrical isolation between adjacent zones.")
    add_bullet(doc, "Develop safe, debounced 3.3V contact detection firmware on the ESP32 DevKit V1 capable of identifying the exact zone touched and verifying completion via a dedicated Finish Pad.")
    add_bullet(doc, "Integrate rich local feedback comprising a DFPlayer Mini audio module (001.mp3, 002.mp3, 003.mp3), 16x2 I2C LCD, and Red/Yellow/Green status LEDs.")
    add_bullet(doc, "Build a Python Flask REST API and SQLite database to persist player profiles, games, mistake events, and zone statistics.")
    add_bullet(doc, "Create a dark-themed arcade web dashboard featuring live monitoring, four-zone analytics, leaderboards, and CSV report export.")

    add_heading_2(doc, "5.2 Secondary Objectives")
    add_bullet(doc, "Ensure full offline gameplay resilience on the ESP32 so visitors can play uninterruptedly even if Wi-Fi disconnects.")
    add_bullet(doc, "Provide a software simulation mode inside the web application to validate backend and UI workflows prior to hardware assembly.")
    add_bullet(doc, "Prepare clear, beginner-friendly wiring and calibration documentation for reproducible academic demonstration.")

    # 6. PROPOSED SYSTEM
    add_heading_1(doc, "6. PROPOSED SYSTEM")
    add_body(
        doc,
        "The Smart Buzz Wire Challenge System is designed as a cohesive physical-to-digital arcade platform. "
        "A visitor approaches the game table, enters or selects their player name on the dashboard (or plays as "
        "an exhibition guest), and presses the physical START button. The ESP32 plays a short starting chime "
        "(001.mp3), displays a welcome prompt on the LCD, illuminates status indicators, and begins counting "
        "elapsed time locally."
    )
    add_body(
        doc,
        "As the visitor guides the grounded metal loop from Zone 1 through Zone 4, any wire contact immediately "
        "triggers the corresponding zone alert: the red LED lights up, the DFPlayer plays a loud buzzer sound "
        "(002.mp3), the LCD announces the zone name (e.g., 'Zone 2: Sharp Corner'), the mistake counter "
        "increments, and the event is transmitted over Wi-Fi to the Flask server. After a brief penalty delay, "
        "the player continues until touching the Finish Pad, which plays victory music (003.mp3), activates the "
        "green LED, stops the timer, and saves the completed record for leaderboard ranking."
    )

    # 7. EXISTING SYSTEM VS PROPOSED SYSTEM
    add_heading_1(doc, "7. EXISTING SYSTEM VS PROPOSED SYSTEM")
    comp_rows = [
        ["Track Architecture", "Single continuous conductive wire", "Four electrically isolated zones + Finish Pad"],
        ["Zone Identification", "None (all touches feel identical)", "Exact identification of Zones 1, 2, 3, or 4"],
        ["Audio Feedback", "Simple monotonous buzzer", "MP3 start chime, loud buzzer & victory fanfare"],
        ["Visual Display", "Single lamp or none", "16x2 I2C LCD messages + Red/Yellow/Green LEDs"],
        ["Timing & Finish", "Manual stopwatch or none", "Automated local timer + dedicated Finish sensor"],
        ["Data Storage", "None", "Persistent SQLite database (players, games, events)"],
        ["Analytics & Ranking", "None", "Live dashboard, charts, leaderboard, CSV export"],
        ["Offline Reliability", "Standalone analog only", "Full local ESP32 play + Wi-Fi sync when online"],
    ]
    add_styled_table(doc, ["Parameter", "Existing Traditional System", "Proposed Smart Buzz Wire System"],
                     comp_rows, [1.55, 2.25, 2.47])

    # 8. HARDWARE REQUIREMENTS
    add_heading_1(doc, "8. HARDWARE REQUIREMENTS")
    add_body(
        doc,
        "All component costs listed below are provisional market estimates in Indian Rupees (INR) and must be "
        "verified with local or online electronics suppliers prior to procurement."
    )
    add_heading_2(doc, "8.1 Essential Hardware Components")
    hw_essential = [
        ["ESP32 DevKit V1 (30-Pin)", "1", "Main Wi-Fi microcontroller", "Dual-core 3.3V MCU, GPIO, UART2, I2C", "400 – 550"],
        ["DFPlayer Mini MP3 Module", "1", "Audio playback controller", "UART serial MP3 decoder with microSD slot", "150 – 220"],
        ["microSD Card (4 GB – 16 GB)", "1", "Audio file storage", "FAT32 formatted card holding 001–003.mp3", "250 – 350"],
        ["3W 4Ω / 8Ω Speaker", "1", "Audio output", "Compact enclosed speaker driven by DFPlayer", "100 – 180"],
        ["16x2 I2C LCD (PCF8574)", "1", "Local status display", "2-line character display via I2C interface", "180 – 250"],
        ["4-Ch Logic Level Shifter", "1", "3.3V–5V I2C safety", "BSS138 bidirectional shifter for LCD I2C lines", "40 – 80"],
        ["LEDs (Red, Yellow, Green)", "3+", "Visual state indicators", "5 mm diffused LEDs for mistake/warn/victory", "15 – 30"],
        ["Momentary Push Buttons", "2", "START and RESET controls", "Panel-mount arcade or tactile switches", "60 – 140"],
        ["Conductive Track Wire", "2–3 m", "4-zone twisted wire path", "Thick bare copper / GI wire (8–10 AWG / 2.5–3 mm)", "200 – 350"],
        ["Metal Loop & Insulated Grip", "1", "Player handheld wand", "Rigid loop soldered to flexible GND wire + PVC grip", "80 – 150"],
        ["Regulated 5V DC Power Supply", "1", "System power source", "5V 2A–3A regulated adapter with barrel jack", "200 – 350"],
        ["Resistors, Spacers, Wires", "Set", "Safety & isolation", "220Ω, 1kΩ resistors, nylon couplers, jumpers", "200 – 350"],
    ]
    add_styled_table(
        doc,
        ["Component Name", "Qty", "Purpose", "Technical Description", "Est. Price (INR)"],
        hw_essential,
        [1.55, 0.45, 1.35, 1.95, 0.97],
    )

    add_heading_2(doc, "8.2 Optional Enhancements (Not Required for Core Prototype)")
    hw_optional = [
        ["10kΩ Pull-up Resistors", "5", "Extra noise immunity", "External pull-ups alongside ESP32 internal pull-ups", "20 – 40"],
        ["Large Illuminated Arcade Buttons", "2", "Exhibition ergonomics", "30 mm / 60 mm dome push buttons", "250 – 400"],
        ["Acrylic / Plywood Enclosure", "1", "Professional finish", "Custom CNC/hand-cut exhibition tabletop housing", "500 – 1000"],
    ]
    add_styled_table(
        doc,
        ["Optional Component", "Qty", "Purpose", "Technical Description", "Est. Price (INR)"],
        hw_optional,
        [1.55, 0.45, 1.35, 1.95, 0.97],
    )

    # 9. SOFTWARE REQUIREMENTS
    add_heading_1(doc, "9. SOFTWARE REQUIREMENTS")
    sw_rows = [
        ["Arduino IDE (v2.x) + ESP32 Core", "Firmware IDE & Compiler", "Used to write, compile, and upload C++ firmware to ESP32."],
        ["ESP32 Arduino C++", "Embedded Programming", "Implements state machine, debouncing, LCD, DFPlayer, and HTTP client."],
        ["DFRobotDFPlayerMini & LiquidCrystal_I2C", "Hardware Libraries", "Drive UART2 MP3 playback and 16x2 I2C character LCD updates."],
        ["Python 3.12+", "Backend Runtime", "Executes the Flask web server, validation logic, and simulation engine."],
        ["Flask", "Web Framework & REST API", "Exposes validated JSON endpoints and serves dashboard templates."],
        ["SQLite", "Relational Database", "Lightweight file-based SQL engine storing players, games, and mistakes."],
        ["HTML5, CSS3, JavaScript", "Frontend Web Stack", "Renders responsive dark-navy arcade UI and polls live game status."],
        ["Chart.js", "Data Visualization Library", "Generates interactive bar, doughnut, and daily trend charts."],
    ]
    add_styled_table(doc, ["Software / Library", "Role", "Purpose in Proposed System"],
                     sw_rows, [1.95, 1.45, 2.87])

    # 10. PHYSICAL MODEL DESIGN
    add_heading_1(doc, "10. PHYSICAL MODEL DESIGN")
    add_body(
        doc,
        "To ensure high visibility and comfortable two-handed or single-handed operation at a college "
        "exhibition booth, a large tabletop form factor is proposed. A provisional tabletop board footprint of "
        "approximately 120 cm (width) × 60 cm (depth) is suggested as a working design reference; final "
        "dimensions may be adjusted during fabrication based on available plywood/MDF sheets and booth space."
    )
    add_bullet(doc, "A rigid plywood or acrylic base finished in matte dark paint or vinyl wrap to highlight the metallic wire path.", "Baseboard & Track Structure: ")
    add_bullet(doc, "Zone 1 features a wide smooth arc (Easy Curve); Zone 2 introduces abrupt 90° bends (Sharp Corner); Zone 3 compresses into tight vertical oscillations (Narrow Zig-Zag); Zone 4 combines compound loops and angled climbs (Final Challenge).", "Four Progressive Zone Shapes: ")
    add_bullet(doc, "A ~25–30 mm diameter conductive ring mounted on a rigid stem inside a non-conductive rubber/PVC grip, trailing a flexible stranded wire to common ESP32 GND.", "Metal Loop Handle: ")
    add_bullet(doc, "START sits at the far left next to an insulated rest post; the dedicated Finish Pad sits at the far right beyond Zone 4.", "START & FINISH Positions: ")
    add_bullet(doc, "The ESP32, DFPlayer Mini, level shifter, and 5V distribution block will be housed in a ventilated rear/under-board enclosure with screw terminals for track wires.", "Electronics Mounting: ")
    add_bullet(doc, "The 16x2 LCD, Red/Yellow/Green LEDs, START/RESET arcade buttons, and 3W speaker grille will be mounted on an angled top operator console facing both the player and audience.", "Console Placement: ")
    add_bullet(doc, "The player stands at the front center of the 120 cm edge, presses START, waits for the start chime, guides the loop without touching any zone wire, and taps the Finish Pad.", "Player Operating Position: ")
    add_diagram(doc, "physical_board_design.png",
                "Figure 1: Conceptual Physical Tabletop Layout (~120 cm × 60 cm Suggested Provisional Dimensions).")

    # 11. FOUR-ZONE TOUCH DETECTION MECHANISM
    add_heading_1(doc, "11. FOUR-ZONE TOUCH DETECTION MECHANISM")
    add_body(
        doc,
        "Reliable zone identification requires complete electrical separation between the four wire segments. "
        "The handheld metal loop is wired permanently to the ESP32 common ground (GND). Each of the four "
        "conductive track sections is mounted on non-conductive nylon or acrylic posts and wired individually "
        "to a dedicated ESP32 GPIO configured with an internal pull-up resistor (INPUT_PULLUP), holding each "
        "segment idle at a safe 3.3V HIGH state."
    )
    add_body(
        doc,
        "When the metal loop contacts Zone N, it completes a low-voltage (< 1 mA) path to GND, pulling only "
        "Zone N's GPIO pin to LOW (0V). Firmware scans the four inputs sequentially and maps the LOW pin "
        "directly to Zone 1, Zone 2, Zone 3, or Zone 4."
    )
    add_heading_2(doc, "11.1 Why Insulating Gaps Are Essential (And Why Tape Alone Fails)")
    add_body(
        doc,
        "A continuous single metal wire conducts electricity uniformly from end to end. Wrapping insulating "
        "adhesive tape over the exterior of a continuous metal wire does not break its internal metallic "
        "continuity—touching Zone 4 would still pull Zone 1's pin LOW. Furthermore, adhesive tape wears through "
        "under repeated friction from a metal loop. Therefore, the metal wire must be physically severed into "
        "four separate pieces joined mechanically via non-conductive insulating couplers (nylon sleeves, epoxy "
        "bridges, or 3D-printed spacers) leaving a 5–8 mm air/insulator gap."
    )
    add_heading_2(doc, "11.2 Debouncing & Adjacent-Zone Contact Handling")
    add_body(
        doc,
        "Mechanical contact between two moving metals produces micro-bounces lasting several milliseconds. "
        "The firmware will apply a non-blocking 50 ms software debounce filter followed by a 1500 ms penalty "
        "cooldown so a single slip counts as exactly one mistake. If the loop momentarily bridges the gap "
        "between two adjacent zones, a deterministic priority scan (Zone 1 → Zone 2 → Zone 3 → Zone 4) will "
        "record only the first detected zone and ignore secondary simultaneous transitions during the cooldown."
    )
    add_diagram(doc, "zone_isolation_schematic.png",
                "Figure 2: Four-Zone Electrical Isolation and Low-Voltage (3.3V) Contact Detection Schematic.")

    # 12. GAME WORKING PRINCIPLE
    add_heading_1(doc, "12. GAME WORKING PRINCIPLE")
    add_body(doc, "The ESP32 firmware will operate as a deterministic seven-stage operational flow:")
    add_bullet(doc, "System waits in standby; LCD displays an exhibition attract prompt and Green LED glows softly.", "1. IDLE: ")
    add_bullet(doc, "Player presses START button; ESP32 initializes a new session, plays 001.mp3, zeroes local counters, and sends a game-start request to Flask.", "2. READY: ")
    add_bullet(doc, "Active timer begins counting in milliseconds; LCD updates live elapsed time and mistake count while polling Zones 1–4 and the Finish Pad.", "3. STARTED: ")
    add_bullet(doc, "Upon wire contact, ESP32 identifies the zone, lights Red LED, plays 002.mp3, displays the zone name on LCD, increments mistake counters, and posts the event to Flask.", "4. MISTAKE DETECTED: ")
    add_bullet(doc, "After a 1500 ms penalty cooldown (Yellow LED warning), Red LED turns off and state returns to STARTED so the player can continue.", "5. CONTINUE: ")
    add_bullet(doc, "Touching the separate Finish Pad stops the timer, lights Green LED, plays 003.mp3, displays final time and mistakes, and saves the completed game record.", "6. FINISHED: ")
    add_bullet(doc, "Pressing RESET (or completing post-game timeout) clears transient displays, turns off alarm LEDs, and prepares IDLE for the next visitor.", "7. RESET: ")
    add_diagram(doc, "game_state_machine.png",
                "Figure 3: Proposed ESP32 Game State Machine and Transition Flow.")

    # 13. SOUND SYSTEM
    add_heading_1(doc, "13. SOUND SYSTEM")
    add_body(
        doc,
        "Audio feedback significantly enhances visitor engagement in crowded exhibition halls. Instead of "
        "a harsh tone generator, the system uses a DFPlayer Mini MP3 decoder module paired with a FAT32-formatted "
        "microSD card and a 3W speaker. Audio tracks will be stored using the proposed numbered convention:"
    )
    audio_rows = [
        ["001.mp3", "Starting Music", "Short 1.5–3s upbeat chime played upon entering READY."],
        ["002.mp3", "Loud Mistake Buzzing Sound", "Sharp 1.0s arcade buzzer played immediately on Zone 1–4 contact."],
        ["003.mp3", "Successful Completion Music", "2.5–4s celebratory fanfare played upon touching the Finish Pad."],
    ]
    add_styled_table(doc, ["Track Filename", "Audio Role", "Trigger & Purpose"],
                     audio_rows, [1.2, 1.85, 3.22])
    add_body(
        doc,
        "The ESP32 communicates with the DFPlayer Mini over Hardware Serial UART2 at 9600 baud (GPIO 16 RX2, "
        "GPIO 17 TX2 via a 1 kΩ series resistor). When a state transition occurs, the ESP32 issues a single "
        "non-blocking play command (e.g., myDFPlayer.playMp3Folder(trackNumber)), while optionally reading the "
        "DFPlayer BUSY pin (GPIO 4) to monitor playback completion."
    )

    # 14. SYSTEM ARCHITECTURE
    add_heading_1(doc, "14. SYSTEM ARCHITECTURE")
    add_body(
        doc,
        "The proposed architecture follows a nine-stage data pipeline from physical contact to web analytics: "
        "Physical Track and Metal Loop → Four Zone Sensors and Finish Sensor → ESP32 Controller → LCD + LEDs "
        "+ DFPlayer + Speaker → Wi-Fi → Flask REST API → SQLite Database → Web Dashboard → Analytics, "
        "Leaderboard and Reports."
    )
    add_body(
        doc,
        "Crucially, the ESP32 implements edge-first autonomy: all timing, zone detection, audio triggers, "
        "LCD updates, and LED feedback run locally on the microcontroller. If Wi-Fi drops during an exhibition, "
        "gameplay continues seamlessly without freezing, and the ESP32 attempts automatic reconnection while "
        "marking hardware connection status on the server once restored."
    )
    add_diagram(doc, "system_architecture.png",
                "Figure 4: End-to-End Edge-First System Architecture Diagram.")

    # 15. CIRCUIT DESIGN AND CONNECTIONS
    add_heading_1(doc, "15. CIRCUIT DESIGN AND CONNECTIONS")
    add_body(
        doc,
        "The proposed ESP32 DevKit V1 GPIO allocation has been verified to avoid SPI flash pins (GPIO 6–11), "
        "boot-strapping pins (GPIO 0, 2, 5, 12, 15), UART0 USB upload pins (GPIO 1, 3), and input-only pins "
        "lacking internal pull-ups (GPIO 34, 35, 36, 39)."
    )
    pin_rows = [
        ["Zone 1 – Easy Curve", "GPIO 32", "INPUT_PULLUP", "To Zone 1 wire segment; loop connects to GND"],
        ["Zone 2 – Sharp Corner", "GPIO 33", "INPUT_PULLUP", "To Zone 2 wire segment; isolated from Zone 1 & 3"],
        ["Zone 3 – Narrow Zig-Zag", "GPIO 25", "INPUT_PULLUP", "To Zone 3 wire segment; isolated from Zone 2 & 4"],
        ["Zone 4 – Final Challenge", "GPIO 26", "INPUT_PULLUP", "To Zone 4 wire segment; isolated from Finish Pad"],
        ["Finish Pad Sensor", "GPIO 27", "INPUT_PULLUP", "To dedicated Finish metal plate"],
        ["START Button", "GPIO 14", "INPUT_PULLUP", "Momentary button to common GND"],
        ["RESET Button", "GPIO 13", "INPUT_PULLUP", "Momentary button to common GND"],
        ["Red LED (Mistake)", "GPIO 23", "OUTPUT", "Via 220Ω–330Ω current-limiting resistor to GND"],
        ["Yellow LED (Warning)", "GPIO 19", "OUTPUT", "Via 220Ω–330Ω current-limiting resistor to GND"],
        ["Green LED (Victory)", "GPIO 18", "OUTPUT", "Via 220Ω–330Ω current-limiting resistor to GND"],
        ["16x2 I2C LCD (SDA / SCL)", "GPIO 21 / 22", "I2C Bus", "Via 3.3V–5V BSS138 level shifter (never raw 5V)"],
        ["DFPlayer Mini (RX2 / TX2)", "GPIO 16 / 17", "UART2 (9600)", "GPIO 17 → 1 kΩ resistor → DFPlayer RX"],
        ["DFPlayer BUSY (Optional)", "GPIO 4", "INPUT_PULLUP", "Reads LOW while audio track is active"],
    ]
    add_styled_table(doc, ["Subsystem / Signal", "ESP32 Pin", "Mode / Bus", "Electrical Connection & Safety Note"],
                     pin_rows, [1.65, 0.95, 1.1, 2.57])
    add_body(
        doc,
        "Electrical Safety Mandates: (1) Mains AC electricity must NEVER be connected anywhere on the wire track "
        "or handle; the entire assembly operates strictly from a regulated 5V DC supply with 3.3V sensing on "
        "the track. (2) 5V logic signals must NEVER be applied directly to ESP32 GPIO pins; therefore, the "
        "5V-powered I2C LCD interfaces through a bidirectional 3.3V–5V level shifter.",
        bold_prefix="Critical Safety Design Rules — ",
    )
    add_diagram(doc, "wiring_block_diagram.png",
                "Figure 5: Proposed Circuit Interconnect Block Diagram Highlighting 3.3V / 5V Isolation.")

    # 16. SOFTWARE SYSTEM DESIGN
    add_heading_1(doc, "16. SOFTWARE SYSTEM DESIGN")
    add_body(
        doc,
        "The server-side application will be implemented in Python using the Flask micro-framework. Incoming "
        "HTTP JSON payloads from the ESP32 (or Simulation Engine) will pass through a dedicated validation "
        "layer checking required fields, data types, valid zone numbers (1–4), and non-negative durations "
        "before committing transactions to SQLite. The backend will expose structured REST endpoints for "
        "heartbeat monitoring, player management, game lifecycle tracking (/start, /mistake, /finish, /reset), "
        "aggregated analytics, and RFC-4180 compliant CSV downloads."
    )

    # 17. DASHBOARD MODULES
    add_heading_1(doc, "17. DASHBOARD MODULES")
    add_body(doc, "The arcade-themed dark-navy web dashboard will comprise nine integrated modules:")
    mod_rows = [
        ["Home Dashboard", "Displays real-time KPIs: average completion time, success %, total mistakes, and most difficult zone."],
        ["Live Game Monitor", "Polls active game state, elapsed timer, active player, zone hit badges, and live event feed."],
        ["Player Management", "Registers visitors, stores optional tags/IDs, and assigns the active player for upcoming rounds."],
        ["Zone Analytics", "Visualizes mistake counts across Zones 1–4 and daily/overall performance trends via Chart.js."],
        ["Game History", "Searchable, filterable log of completed, aborted, and simulated games with duration and mistake counts."],
        ["Leaderboard", "Ranks successful finishes by lowest mistake count and fastest completion time."],
        ["Reports & CSV Export", "Generates downloadable CSV summary reports for faculty evaluation or exhibition records."],
        ["Hardware Status", "Displays ESP32 heartbeat status (Online/Offline), IP address, Wi-Fi signal strength, and state."],
        ["Simulation Mode", "Allows full browser-based testing of Start, Zone 1–4 hits, Finish, and Reset without hardware."],
    ]
    add_styled_table(doc, ["Dashboard Module", "Proposed Functionality"], mod_rows, [1.8, 4.47])
    add_diagram(doc, "dashboard_mockup.png",
                "Figure 6: Conceptual Web Dashboard Layout (Illustrative Layout Prior to Implementation).")

    # 18. DATABASE DESIGN
    add_heading_1(doc, "18. DATABASE DESIGN")
    add_body(
        doc,
        "A normalized SQLite schema will maintain relational integrity across four primary tables plus a "
        "hardware heartbeat table:"
    )
    db_rows = [
        ["players", "id (PK), name (UNIQUE), email_or_tag, created_at", "Stores registered players and exhibition visitors."],
        ["games", "id (PK), game_uuid, player_id (FK), status, start_time, finish_time, duration_seconds, mistake_count, result, source, is_simulated", "Tracks every game session, result (WIN/ABORTED/IN_PROGRESS), and whether it came from hardware or simulation."],
        ["mistake_events", "id (PK), game_id (FK), zone_number (1–4), zone_name, elapsed_seconds, recorded_at, is_simulated", "Logs each individual zone mistake with timestamp and game offset."],
        ["zone_stats", "zone_number (PK 1–4), zone_name, difficulty_label, total_mistakes", "Maintains zone metadata and aggregated mistake counters."],
        ["hardware_status", "device_id (PK), ip_address, firmware_version, current_state, wifi_rssi, last_heartbeat", "Tracks live ESP32 connectivity and diagnostic telemetry."],
    ]
    add_styled_table(doc, ["Table Name", "Key Columns & Constraints", "Purpose & Relationships"],
                     db_rows, [1.25, 2.55, 2.47])

    # 19. IMPLEMENTATION METHODOLOGY
    add_heading_1(doc, "19. IMPLEMENTATION METHODOLOGY")
    add_body(doc, "Construction and software development will follow ten sequential engineering stages:")
    stages = [
        "1. Circuit prototyping on breadboard with 3.3V/5V safety verification.",
        "2. Four-zone contact detection testing using jumper wires and serial monitor logs.",
        "3. DFPlayer Mini and microSD audio integration (001.mp3–003.mp3).",
        "4. 16x2 I2C LCD (via level shifter) and Red/Yellow/Green LED integration.",
        "5. Full ESP32 local state machine firmware development with debouncing.",
        "6. Python Flask REST API and SQLite database development.",
        "7. Dark-navy arcade web dashboard and Chart.js frontend implementation.",
        "8. ESP32-to-Flask Wi-Fi HTTP telemetry and offline fallback integration.",
        "9. Physical 120 cm × 60 cm (provisional) board fabrication, zone mounting, and wiring.",
        "10. Full system calibration, simulation testing, and faculty exhibition rehearsal.",
    ]
    for s in stages:
        add_bullet(doc, s)

    # 20. TESTING AND EVALUATION
    add_heading_1(doc, "20. TESTING AND EVALUATION")
    add_body(
        doc,
        "Because this project is currently at the proposal stage, physical hardware and full software tests "
        "have not yet been executed. The table below defines the proposed verification plan and evaluation "
        "metrics to be measured once implementation is completed."
    )
    tc_rows = [
        ["TC-01", "Start Game Trigger", "Press START button", "001.mp3 plays, LCD welcomes player, timer starts, API logs start."],
        ["TC-02", "Zone 1–4 Isolation", "Touch each zone individually", "Only the touched zone triggers; adjacent zones remain HIGH."],
        ["TC-03", "Simultaneous Contact", "Bridge Zone 1–2 gap", "First-touch priority logs single mistake; cooldown blocks duplicates."],
        ["TC-04", "Audio & LCD Mapping", "Trigger mistakes in Zones 1–4", "002.mp3 plays, Red LED lights, LCD displays exact zone name."],
        ["TC-05", "Finish Detection", "Touch dedicated Finish Pad", "003.mp3 plays, Green LED lights, timer stops, WIN saved in DB."],
        ["TC-06", "Duration & Mistake Accuracy", "Complete timed run with N errors", "Dashboard matches LCD completion time and mistake count."],
        ["TC-07", "Wi-Fi Disconnection", "Disable router mid-game", "ESP32 completes game locally with audio/LCD without crashing."],
        ["TC-08", "Next-Player Reset", "Press RESET after completion", "Counters zero out, alarm LEDs clear, system returns to IDLE."],
    ]
    add_styled_table(doc, ["ID", "Test Scenario", "Input Action", "Expected Verification Criterion (Planned)"],
                     tc_rows, [0.65, 1.5, 1.65, 2.47])
    add_body(
        doc,
        "Planned Performance Metrics: Touch-detection reliability (% of deliberate contacts registered), "
        "false-trigger rate (unintended hits from vibration/noise), HTTP event-delivery success rate, and "
        "local feedback response latency (contact-to-LED/audio delay).",
        bold_prefix="Proposed Evaluation Metrics — ",
    )

    # 21. ESTIMATED PROJECT BUDGET
    add_heading_1(doc, "21. ESTIMATED PROJECT BUDGET")
    add_body(
        doc,
        "Note: All figures below are preliminary estimates in Indian Rupees (INR) prepared for academic "
        "planning and require vendor verification before purchasing."
    )
    budget_rows = [
        ["Core Electronics (ESP32, DFPlayer, LCD, Shifter, microSD, Speaker)", "1,260 – 1,830"],
        ["Indicators, Buttons & Loop Hardware (LEDs, switches, wire, grip)", "355 – 670"],
        ["Physical Board Construction (120×60 cm base, spacers, paint/enclosure)", "700 – 1,300"],
        ["Wiring, Resistors, Terminals & Connectors", "200 – 350"],
        ["Regulated 5V DC Power Supply (2A–3A adapter + jack)", "200 – 350"],
        ["Optional Improvements (Illuminated arcade buttons, acrylic cover)", "270 – 1,440 (Optional)"],
        ["Contingency Reserve (~10–15% for spares/replacement parts)", "350 – 550"],
        ["Estimated Core Total (Excluding Optional Upgrades)", "Approx. ₹ 3,065 – ₹ 5,050"],
    ]
    add_styled_table(doc, ["Budget Category", "Estimated Cost Range (INR)"],
                     budget_rows, [4.3, 1.97])

    # 22. PROJECT DEVELOPMENT TIMELINE
    add_heading_1(doc, "22. PROJECT DEVELOPMENT TIMELINE")
    tl_rows = [
        ["Week 1", "Finalize circuit design, procure components, verify 3.3V/5V safety & breadboard test."],
        ["Week 2", "Develop ESP32 local firmware (state machine, debouncing, DFPlayer audio, LCD, LEDs)."],
        ["Week 3", "Build Python Flask REST API, SQLite schema, input validation, and CSV export."],
        ["Week 4", "Develop dark arcade web dashboard, Chart.js analytics, and Simulation Mode."],
        ["Week 5", "Integrate ESP32 Wi-Fi telemetry; fabricate 120×60 cm board and mount isolated zones."],
        ["Week 6", "End-to-end calibration, fault testing (Wi-Fi drop, bounce), documentation & exhibition prep."],
    ]
    add_styled_table(doc, ["Timeline", "Planned Milestones & Deliverables"], tl_rows, [1.1, 5.17])
    add_diagram(doc, "timeline_gantt.png",
                "Figure 7: Proposed Six-Week Implementation Schedule.")

    # 23. EXPECTED OUTCOMES
    add_heading_1(doc, "23. EXPECTED OUTCOMES")
    add_bullet(doc, "A working, large-format exhibition game capable of accurately pinpointing mistakes across four distinct difficulty zones.")
    add_bullet(doc, "Synchronized audio, LCD, and LED feedback delivering an engaging arcade-grade user experience.")
    add_bullet(doc, "A live web analytics dashboard tracking completion times, success percentages, hardest zones, and visitor leaderboards.")
    add_bullet(doc, "Demonstrated offline resilience on the ESP32 combined with clean REST/SQLite software architecture.")

    # 24. ADVANTAGES AND APPLICATIONS
    add_heading_1(doc, "24. ADVANTAGES AND APPLICATIONS")
    add_bullet(doc, "College tech fests, open-day demonstrations, and interactive IoT showcases.", "Academic Exhibitions: ")
    add_bullet(doc, "Hands-on teaching aid demonstrating pull-up sensing, state machines, UART/I2C protocols, and REST APIs.", "STEM & Embedded Education: ")
    add_bullet(doc, "Gamified steady-hand stations at science museums, maker faires, and corporate engagement booths.", "Interactive Entertainment: ")
    add_bullet(doc, "Low-voltage 3.3V/5V operation with zero mains exposure on the player-accessible track.", "Safe Public Operation: ")

    # 25. LIMITATIONS
    add_heading_1(doc, "25. LIMITATIONS")
    add_bullet(doc, "Repeated metal-on-metal friction may oxidize or scratch wire surfaces over time, requiring periodic cleaning.", "Mechanical Wear & Oxidation: ")
    add_bullet(doc, "Very brief glancing touches shorter than the software debounce window may not register.", "Contact Reliability vs. Debounce: ")
    add_bullet(doc, "Physical vibration from heavy table knocks could momentarily trigger sensitive bends if wire stiffness is insufficient.", "Mechanical Vibration / False Triggers: ")
    add_bullet(doc, "Although gameplay runs offline, live dashboard updates require an active local Wi-Fi link.", "Wi-Fi Dependency for Telemetry: ")
    add_bullet(doc, "3W speaker volume may require a quiet-to-moderate indoor hall; noisy outdoor venues could need an external amplifier.", "Audio & Power Limits: ")
    add_bullet(doc, "Loop diameter and zone spacing must be calibrated physically to balance fair difficulty.", "Manual Calibration Need: ")

    # 26. FUTURE ENHANCEMENTS
    add_heading_1(doc, "26. FUTURE ENHANCEMENTS")
    add_bullet(doc, "Selectable Easy/Medium/Hard modes using interchangeable metal loop sizes or tighter penalty timers.", "Multiple Difficulty Levels: ")
    add_bullet(doc, "Automated ELO/tier badges and daily tournament brackets on the leaderboard.", "Player Ranking & Tournament Mode: ")
    add_bullet(doc, "Side-by-side dual tracks syncing to the same Flask server for head-to-head races.", "Multiplayer Mode: ")
    add_bullet(doc, "Optical or capacitive proximity sensors for non-contact near-miss warnings.", "Touchless Proximity Sensing: ")
    add_bullet(doc, "Progressive Web App (PWA) mobile view and RFID/QR badge scanning for instant player sign-in.", "Mobile Dashboard & Auto Player ID: ")

    # 27. CONCLUSION
    add_heading_1(doc, "27. CONCLUSION")
    add_body(
        doc,
        "The Smart Buzz Wire Challenge System bridges classical hands-on arcade entertainment with modern "
        "embedded systems, IoT networking, and data analytics. By segmenting the conductive track into four "
        "electrically isolated zones, adding a dedicated Finish Pad, safeguarding 3.3V GPIO electronics, and "
        "connecting local ESP32 gameplay to a Flask + SQLite web dashboard, the proposed project offers both "
        "high visitor engagement and meaningful technical depth. Once assembled and tested according to the "
        "six-week engineering roadmap, it is expected to serve as an exemplary academic exhibition system."
    )

    # 28. REFERENCES
    add_heading_1(doc, "28. REFERENCES")
    add_body(
        doc,
        "The architectural specifications in this proposal rely on official hardware and software documentation "
        "listed below. Custom pin assignments, 120×60 cm layout geometry, and database schemas represent original "
        "design decisions formulated for this project."
    )
    refs = [
        "1. Espressif Systems — ESP32 Series Technical Reference Manual & ESP32-WROOM-32 Datasheet (GPIO, strapping pins, I2C, and UART specifications).",
        "2. Arduino-ESP32 Official Documentation — Espressif Arduino Core for ESP32 (WiFi, HTTPClient, and digital I/O APIs).",
        "3. DFRobot Official Wiki — DFPlayer Mini SKU:DFR0299 Product Documentation (UART protocol, microSD FAT32 layout, and speaker specifications).",
        "4. Pallets Projects — Flask Official Documentation (Application routing, JSON request handling, and Blueprints).",
        "5. SQLite Consortium — SQLite Official Documentation (Relational schema design, foreign keys, and ACID transactions).",
        "6. Chart.js Official Documentation — Open-source HTML5 Canvas charting library for responsive web dashboards.",
    ]
    for ref in refs:
        add_body(doc, ref, space_after=4)

    doc.save(OUT_PATH)
    print("Generated:", OUT_PATH)


if __name__ == "__main__":
    build_proposal()
