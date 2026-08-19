"""Generates SUMMARY.pdf at the repo root from docs/SUMMARY.md's content.

Run after confirming the course code:
    python scripts/make_summary_pdf.py
"""

import os

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_PATH = os.path.join(ROOT, "SUMMARY.pdf")

# ---- EDIT BEFORE SUBMITTING ----
COURSE_CODE = "<COURSE CODE>"
GROUP_ID = "5"
MEMBER_NAMES = "Lucky Bohra N (2441664), Neel Vikram Jadhav (2441636), Shreyas V (2441656)"
TRACK = "Track 1 — Warehouse Logistics Agent (Unit 2, Informed Search)"
GITHUB_URL = "https://github.com/Poolverine24/warehouse-logistics-agent"
# ---------------------------------

styles = getSampleStyleSheet()
title_style = ParagraphStyle("TitleSmall", parent=styles["Title"], fontSize=16, spaceAfter=4)
h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=11.5, spaceBefore=8, spaceAfter=4,
                     textColor=colors.HexColor("#1a237e"))
body = ParagraphStyle("BodySmall", parent=styles["Normal"], fontSize=9, leading=12)
mono = ParagraphStyle("Mono", parent=styles["Normal"], fontName="Courier", fontSize=8.5, leading=11)

doc = SimpleDocTemplate(
    OUT_PATH, pagesize=A4,
    topMargin=14 * mm, bottomMargin=14 * mm, leftMargin=16 * mm, rightMargin=16 * mm,
)

story = []

story.append(Paragraph("AI Express Hackathon — Technical Summary Sheet", title_style))
story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1a237e")))
story.append(Spacer(1, 6))

# 1. Header & Team Info
header_table = Table(
    [
        ["Course Code", COURSE_CODE, "Group ID", GROUP_ID],
        ["Team Members", MEMBER_NAMES, "", ""],
        ["Selected Track", TRACK, "", ""],
        ["GitHub Repository", GITHUB_URL, "", ""],
    ],
    colWidths=[32 * mm, 65 * mm, 22 * mm, 45 * mm],
)
header_table.setStyle(TableStyle([
    ("FONTSIZE", (0, 0), (-1, -1), 9),
    ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
    ("FONTNAME", (2, 0), (2, 0), "Helvetica-Bold"),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ("TOPPADDING", (0, 0), (-1, -1), 4),
    ("SPAN", (1, 1), (3, 1)),
    ("SPAN", (1, 2), (3, 2)),
    ("SPAN", (1, 3), (3, 3)),
    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c4c7c5")),
]))
story.append(header_table)

# 2. PEAS Framework Matrix
story.append(Paragraph("PEAS Framework Matrix", h2))
peas_label = ParagraphStyle("PeasLabel", parent=body, fontSize=9, fontName="Helvetica-Bold")
peas_value = ParagraphStyle("PeasValue", parent=body, fontSize=9, leading=11.5)
peas_table = Table(
    [
        [Paragraph("Performance Measure", peas_label),
         Paragraph("Minimize total path cost (steps) and total nodes expanded across both legs "
                    "of the delivery; complete the run without colliding with shelf obstacles", peas_value)],
        [Paragraph("Environment", peas_label),
         Paragraph("12×8 grid warehouse with static shelf obstacles — fully observable, "
                    "deterministic, static, discrete, single-agent", peas_value)],
        [Paragraph("Actuators", peas_label),
         Paragraph("Move Up / Down / Left / Right one grid cell; pick up the package; deliver it at the bay", peas_value)],
        [Paragraph("Sensors", peas_label),
         Paragraph("Full grid map (shelf layout), current position, package coordinates, loading-bay coordinates", peas_value)],
    ],
    colWidths=[42 * mm, 122 * mm],
)
peas_table.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c4c7c5")),
    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#eef0fb")),
]))
story.append(peas_table)

# 3. Core Algorithmic Formulation
story.append(Paragraph("Core Algorithmic Formulation", h2))
story.append(Paragraph(
    "The trip is two sequential, independently-optimal A* searches: "
    "<b>start &rarr; package</b>, then <b>package &rarr; bay</b>.", body))
story.append(Paragraph(
    "<b>State space:</b> S = {(x, y) : 0 &le; x &lt; W, 0 &le; y &lt; H, (x, y) is not a shelf cell}, "
    "4-connected movement (no diagonals)", mono))
story.append(Paragraph(
    "<b>Initial state:</b> Leg 1 — the forklift's start cell. Leg 2 — the package cell, "
    "once leg 1 completes and the package is picked up.", mono))
story.append(Paragraph(
    "<b>Goal test:</b> Leg 1 — (x, y) == package. Leg 2 — (x, y) == bay.", mono))
story.append(Paragraph(
    "<b>Path cost:</b> g(n) = number of moves taken from the leg's start (uniform step cost = 1 per move)", mono))
story.append(Paragraph(
    "<b>Heuristic:</b> h(n) = |x &minus; x_goal| + |y &minus; y_goal|  (Manhattan distance) &mdash; admissible "
    "and consistent on a 4-connected, uniform-cost grid, which is what guarantees A* returns the optimal "
    "path on each leg", mono))
story.append(Paragraph(
    "<b>Evaluation function:</b> f(n) = g(n) + h(n), expanded via a binary-heap priority queue with a "
    "monotonic tie-breaking counter (so ties on f never compare coordinate tuples directly); stale heap "
    "entries for already-expanded nodes are skipped when popped", mono))

# 4. Complexity Analysis
story.append(Paragraph("Complexity Analysis", h2))
cell = ParagraphStyle("Cell", parent=body, fontSize=8.3, leading=10.5)
cell_bold = ParagraphStyle("CellBold", parent=cell, fontName="Helvetica-Bold")
cell_head = ParagraphStyle("CellHead", parent=cell, fontName="Helvetica-Bold", textColor=colors.white)

complexity_table = Table(
    [
        [Paragraph("", cell_head), Paragraph("Theoretical", cell_head), Paragraph("Observed (12×8 grid, 52 free cells)", cell_head)],
        [Paragraph("Time Complexity", cell_bold),
         Paragraph("O(b<super>d</super>) generally (b = 4 branching factor); bounded by "
                    "O(E log V) &asymp; O(V log V) with a binary-heap priority queue, V = free cells, E &asymp; 4V", cell),
         Paragraph("Leg 1 (start&rarr;package): 24 nodes expanded, &asymp;0.09 ms.<br/>"
                    "Leg 2 (package&rarr;bay): 34 nodes expanded, &asymp;0.09 ms.", cell)],
        [Paragraph("Space Complexity", cell_bold),
         Paragraph("O(V) for the open/closed sets and g-score table", cell),
         Paragraph("Peak open/closed sets &le; 52 entries per leg", cell)],
        [Paragraph("Path Optimality", cell_bold),
         Paragraph("Optimal on each leg, since h(n) is admissible &amp; consistent", cell),
         Paragraph("Leg 1 cost 14, Leg 2 cost 15 &rarr; <b>total path cost 29</b>, "
                    "<b>total nodes expanded 58</b>, total search time &asymp;0.18 ms", cell)],
    ],
    colWidths=[28 * mm, 62 * mm, 74 * mm],
)
complexity_table.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c4c7c5")),
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a237e")),
]))
story.append(complexity_table)

story.append(Spacer(1, 8))
story.append(Paragraph(
    "<i>Note: replace the course code placeholder above with the actual course code before submitting.</i>",
    ParagraphStyle("Note", parent=body, fontSize=7.5, textColor=colors.grey),
))

doc.build(story)
print(f"Wrote {OUT_PATH}")
