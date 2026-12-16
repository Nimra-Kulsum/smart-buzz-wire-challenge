"""
Builds a concise, clean 2-to-3 page academic project brief:
Smart_Buzz_Wire_Project_Brief.docx

Rules followed:
- Strictly 2 to 3 A4 pages.
- No department name, no college name, no personal/institutional placeholders.
- Focused purely on the project model name and what the system does.
- Proposal-stage future tense (hardware not yet assembled/tested).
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
OUT_PATH = os.path.join(ROOT_DIR, "Smart_Buzz_Wire_Project_Brief.docx")

NAVY = RGBColor(15, 41, 74)
BLUE = RGBColor(30, 64, 175)
TEXT_DARK = RGBColor(30, 41, 59)
MUTED = RGBColor(100, 116, 139)


def _shade(cell, fill_hex):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def _margins(cell, top=55, bottom=55, left=95, right=95):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _borders(table):
    tblPr = table._tbl.tblPr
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


def _add_page_field(run, name):
    run._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="begin" w:dirty="true"/>' % nsdecls("w")))
    run._r.append(parse_xml(r'<w:instrText %s xml:space="preserve"> %s </w:instrText>' % (nsdecls("w"), name)))
    run._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w")))
    run._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w")))


def _h(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = NAVY
    p._p.get_or_add_pPr().append(
        parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="2" w:color="0F294A"/></w:pBdr>')
    )
    return p


def _p(doc, text, bold_prefix=None, after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.12
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Calibri"
        rb.font.size = Pt(10)
        rb.font.bold = True
        rb.font.color.rgb = TEXT_DARK
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.color.rgb = TEXT_DARK
    return p


def _b(doc, text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.1
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Calibri"
        rb.font.size = Pt(9.8)
        rb.font.bold = True
        rb.font.color.rgb = TEXT_DARK
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(9.8)
    r.font.color.rgb = TEXT_DARK
    return p


def _table(doc, headers, rows, widths):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    _borders(t)
    hdr = t.rows[0]
    hdr._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    hdr._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    for i, h in enumerate(headers):
        c = hdr.cells[i]
        c.width = Inches(widths[i])
        _shade(c, "0F294A")
        _margins(c)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.font.name = "Calibri"
        r.font.size = Pt(9.3)
        r.font.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)
    for r_idx, row_data in enumerate(rows):
        row = t.rows[r_idx + 1]
        row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        fill = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            c = row.cells[c_idx]
            c.width = Inches(widths[c_idx])
            c.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            _shade(c, fill)
            _margins(c, top=45, bottom=45, left=90, right=90)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08
            r = p.add_run(val)
            r.font.name = "Calibri"
            r.font.size = Pt(9.1)
            r.font.color.rgb = TEXT_DARK
            if c_idx == 0:
                r.font.bold = True
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)


def build_brief():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.top_margin = Mm(16)
    sec.bottom_margin = Mm(16)
    sec.left_margin = Mm(18)
    sec.right_margin = Mm(18)

    # Clean footer with only project model name + page numbers (no dept/college)
    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fl = ftr.add_run("SMART BUZZ WIRE CHALLENGE SYSTEM  |  Page ")
    fl.font.name = "Calibri"
    fl.font.size = Pt(8.5)
    fl.font.color.rgb = MUTED
    rp = ftr.add_run()
    rp.font.name = "Calibri"
    rp.font.size = Pt(8.5)
    rp.font.color.rgb = MUTED
    _add_page_field(rp, "PAGE")
    fm = ftr.add_run(" of ")
    fm.font.name = "Calibri"
    fm.font.size = Pt(8.5)
    fm.font.color.rgb = MUTED
    rn = ftr.add_run()
    rn.font.name = "Calibri"
    rn.font.size = Pt(8.5)
    rn.font.color.rgb = MUTED
    _add_page_field(rn, "NUMPAGES")

    # Title Banner (Model Name Only — No Dept or College)
    pt = doc.add_paragraph()
    pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pt.paragraph_format.space_after = Pt(2)
    rt = pt.add_run("SMART BUZZ WIRE CHALLENGE SYSTEM")
    rt.font.name = "Calibri"
    rt.font.size = Pt(18)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    ps = doc.add_paragraph()
    ps.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ps.paragraph_format.space_after = Pt(8)
    rs = ps.add_run("An Interactive Multi-Zone Steady-Hand Game Using ESP32, IoT and Web-Based Analytics")
    rs.font.name = "Calibri"
    rs.font.size = Pt(11)
    rs.font.italic = True
    rs.font.color.rgb = BLUE

    # 1. Project Overview
    _h(doc, "1. Project Model Overview")
    _p(
        doc,
        "The Smart Buzz Wire Challenge System is a proposed interactive hardware-and-software exhibition model. "
        "Visitors will guide a handheld metal loop along a large tabletop conductive wire track (suggested "
        "provisional size ~120 cm × 60 cm) from START to FINISH without touching the wire. Unlike conventional "
        "buzz wire games that only sound a single generic buzzer and record no data, the proposed model divides "
        "the track into four electrically isolated zones paired with a dedicated Finish Pad, MP3 sound effects, "
        "LCD status prompts, LED indicators, and a live web analytics dashboard."
    )

    # 2. Four-Zone Track & Finish Detection
    _h(doc, "2. Four-Zone Isolation & Working Principle")
    _p(
        doc,
        "The conductive wire track will be physically cut into four independent sections separated by non-conductive "
        "insulating spacers (adhesive tape alone cannot break metallic continuity): Zone 1 (Easy Curve), Zone 2 "
        "(Sharp Corner), Zone 3 (Narrow Zig-Zag), and Zone 4 (Final Challenge). Each zone connects to a dedicated "
        "3.3V ESP32 INPUT_PULLUP pin, while the handheld metal loop acts as the common ground (GND) contact. Touching "
        "any zone pulls only that pin LOW, enabling exact zone identification with software debouncing (50 ms) and a "
        "1.5-second penalty cooldown. A separate Finish Pad on GPIO 27 verifies true game completion."
    )
    _p(
        doc,
        "IDLE (standby) → READY (START pressed, 001.mp3 chime plays) → STARTED (live timer & zone polling) → "
        "MISTAKE DETECTED (002.mp3 loud buzzer, Red LED, LCD displays zone name, mistake count increments, continue "
        "after delay) → FINISHED (Finish Pad touched, 003.mp3 victory music, Green LED, timer stops & record saved) → "
        "RESET (ready for next visitor).",
        bold_prefix="Game State Flow: ",
    )

    zone_rows = [
        ["Zone 1 – Easy Curve", "GPIO 32", "Wide smooth arc for beginner warm-up"],
        ["Zone 2 – Sharp Corner", "GPIO 33", "Abrupt 90° turns testing steady wrist rotation"],
        ["Zone 3 – Narrow Zig-Zag", "GPIO 25", "Tight vertical bends requiring high control"],
        ["Zone 4 – Final Challenge", "GPIO 26", "Compound bends leading to the Finish Pad"],
        ["Finish Pad (Dedicated)", "GPIO 27", "Separate metal plate confirming true completion"],
    ]
    _table(doc, ["Track Section", "ESP32 Pin", "Design Purpose"], zone_rows, [1.85, 0.95, 3.9])

    # Compact Physical Layout Visual
    p_img1 = doc.add_paragraph()
    p_img1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img1.paragraph_format.space_before = Pt(3)
    p_img1.paragraph_format.space_after = Pt(2)
    p_img1.paragraph_format.keep_with_next = True
    p_img1.add_run().add_picture(os.path.join(DIAGRAMS_LIGHT, "physical_board_design.png"), width=Inches(6.0))
    c1 = doc.add_paragraph()
    c1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c1.paragraph_format.space_after = Pt(4)
    rc1 = c1.add_run("Figure 1: Conceptual Physical Board Layout (~120 cm × 60 cm Suggested Dimension).")
    rc1.font.name = "Calibri"
    rc1.font.size = Pt(8.8)
    rc1.font.italic = True
    rc1.font.color.rgb = MUTED

    # 3. Hardware & Software Architecture
    _h(doc, "3. Key Hardware, Audio & Software Components")
    comp_rows = [
        ["Controller & Safety", "ESP32 DevKit V1 (3.3V GPIO only; no mains on track; 3.3V–5V level shifter for LCD)"],
        ["Track & Sensors", "4 isolated wire zones (GPIOs 32, 33, 25, 26), Finish Pad (GPIO 27), grounded metal loop"],
        ["Audio System", "DFPlayer Mini + FAT32 microSD (001.mp3 Start, 002.mp3 Buzz, 003.mp3 Victory) + 3W speaker"],
        ["Local User Interface", "16×2 I2C LCD, Red/Yellow/Green LEDs (via 220Ω resistors), START & RESET buttons"],
        ["Backend & Database", "Python Flask REST API + SQLite (players, games, mistake_events, zone_stats tables)"],
        ["Web Dashboard", "Dark-navy HTML5/CSS3/JS + Chart.js UI (live monitor, zone charts, leaderboard, CSV, Demo Mode)"],
    ]
    _table(doc, ["Subsystem", "Proposed Specification & Role"], comp_rows, [1.55, 5.15])

    _p(
        doc,
        "The ESP32 will manage all core gameplay (zone detection, audio, LCD, LEDs, and timing) locally so the game "
        "continues working even if Wi-Fi disconnects. When Wi-Fi is available, the ESP32 transmits JSON events to "
        "Flask for live analytics and leaderboard updates.",
        bold_prefix="Offline-Resilient IoT Design: ",
    )

    p_img2 = doc.add_paragraph()
    p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img2.paragraph_format.space_before = Pt(3)
    p_img2.paragraph_format.space_after = Pt(2)
    p_img2.paragraph_format.keep_with_next = True
    p_img2.add_run().add_picture(os.path.join(DIAGRAMS_LIGHT, "system_architecture.png"), width=Inches(6.0))
    c2 = doc.add_paragraph()
    c2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c2.paragraph_format.space_after = Pt(4)
    rc2 = c2.add_run("Figure 2: End-to-End Edge-First System Architecture.")
    rc2.font.name = "Calibri"
    rc2.font.size = Pt(8.8)
    rc2.font.italic = True
    rc2.font.color.rgb = MUTED

    # 4. Budget & Expected Outcomes
    _h(doc, "4. Estimated Budget & Expected Outcomes")
    _p(
        doc,
        "Core electronics (ESP32, DFPlayer, microSD, speaker, LCD, level shifter, LEDs, buttons), wiring, 5V "
        "regulated supply, and physical board construction are estimated at approximately ₹ 3,065 – ₹ 5,050 INR "
        "(preliminary estimates requiring vendor verification before purchase; physical model not yet assembled or tested)."
    )
    _b(doc, "Accurate mistake detection pinpointable to Zones 1–4 with dedicated Finish Pad timing.", "Multi-Zone Precision: ")
    _b(doc, "High visitor engagement through synchronized MP3 audio, LCD zone alerts, and colored LEDs.", "Arcade Experience: ")
    _b(doc, "Real database analytics showing average completion time, success %, hardest zone, leaderboard, and CSV reports.", "Live Web Analytics: ")
    _b(doc, "Built-in Demo/Simulation Mode allowing complete software testing prior to hardware assembly.", "Pre-Hardware Testability: ")

    doc.save(OUT_PATH)
    print("Generated:", OUT_PATH)


if __name__ == "__main__":
    build_brief()
