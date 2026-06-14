"""
Smart Home Energy Monitoring System
PDF Report Generator
Author: Anupam Santra
"""

import os
from datetime import datetime
from pathlib import Path
from typing import List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

OUTPUT_DIR = Path(__file__).parent.parent / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

# ── Colour palette ────────────────────────────────────────
TEAL       = colors.HexColor("#0D9488")
TEAL_LIGHT = colors.HexColor("#CCFBF1")
DARK       = colors.HexColor("#0F172A")
SLATE      = colors.HexColor("#475569")
WHITE      = colors.white
RED        = colors.HexColor("#EF4444")
AMBER      = colors.HexColor("#F59E0B")
GREEN      = colors.HexColor("#22C55E")


def _alert_color(alert: str) -> colors.Color:
    if "OVERLOAD" in alert:
        return RED
    if "HIGH" in alert:
        return AMBER
    return GREEN


def generate_pdf_report(history: list, summary: dict, tariff: float) -> str:
    """
    Generate a styled PDF report from simulation history.
    Returns the path to the generated file.
    """
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = OUTPUT_DIR / f"energy_report_{timestamp_str}.pdf"

    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "Title", parent=styles["Title"],
        fontSize=22, textColor=DARK,
        spaceAfter=4, fontName="Helvetica-Bold",
    )
    sub_style = ParagraphStyle(
        "Sub", parent=styles["Normal"],
        fontSize=10, textColor=SLATE,
        spaceAfter=2,
    )
    section_style = ParagraphStyle(
        "Section", parent=styles["Heading2"],
        fontSize=13, textColor=TEAL,
        fontName="Helvetica-Bold", spaceBefore=14, spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "Body", parent=styles["Normal"],
        fontSize=9, textColor=DARK, leading=14,
    )

    story = []

    # ── Header ────────────────────────────────────────────
    story.append(Paragraph("⚡ Smart Home Energy Monitoring System", title_style))
    story.append(Paragraph(
        f"Energy Consumption Report  ·  Generated: {datetime.now().strftime('%d %B %Y, %H:%M:%S')}",
        sub_style
    ))
    story.append(Paragraph(
        "Author: Anupam Santra  ·  GitHub: github.com/Anupam-Santra  ·  Axenova Labs Pvt. Ltd.",
        sub_style
    ))
    story.append(HRFlowable(width="100%", thickness=2, color=TEAL, spaceAfter=10))

    # ── Summary Cards ─────────────────────────────────────
    story.append(Paragraph("Session Summary", section_style))

    kwh   = summary.get("total_kwh", 0)
    cost  = summary.get("estimated_cost_inr", 0)
    avg_w = summary.get("avg_power_w", 0)
    peak  = summary.get("peak_power_w", 0)
    alerts_n = summary.get("alert_count", 0)
    dur   = summary.get("session_duration_min", 0)

    summary_data = [
        ["Metric", "Value"],
        ["Session Duration", f"{dur} minutes"],
        ["Total Energy Consumed", f"{kwh:.4f} kWh"],
        ["Estimated Cost", f"₹ {cost:.2f}"],
        ["Average Power", f"{avg_w:.1f} W"],
        ["Peak Power", f"{peak:.1f} W"],
        ["Alert Events", str(alerts_n)],
        ["Tariff Applied", f"₹ {tariff:.2f} / kWh"],
    ]

    summary_table = Table(summary_data, colWidths=[8*cm, 8*cm])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0), TEAL),
        ("TEXTCOLOR",    (0, 0), (-1, 0), WHITE),
        ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, 0), 10),
        ("ALIGN",        (0, 0), (-1, -1), "CENTER"),
        ("BACKGROUND",   (0, 1), (-1, -1), TEAL_LIGHT),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, TEAL_LIGHT]),
        ("FONTSIZE",     (0, 1), (-1, -1), 9),
        ("GRID",         (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("TOPPADDING",   (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 6),
        ("ROUNDEDCORNERS", [4]),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 14))

    # ── Detailed Readings Table ────────────────────────────
    story.append(Paragraph("Detailed Readings Log", section_style))
    story.append(Paragraph(
        f"Showing last {min(len(history), 50)} readings from this session.",
        body_style
    ))
    story.append(Spacer(1, 6))

    headers = ["Timestamp", "V (V)", "I (A)", "P (W)", "Energy (Wh)", "Cost (₹)", "PF", "Alert"]
    table_data = [headers]

    recent = history[-50:] if len(history) > 50 else history
    for r in recent:
        table_data.append([
            r.get("timestamp", "") if isinstance(r, dict) else r.timestamp,
            str(r.get("voltage",  r.voltage  if not isinstance(r, dict) else 0)),
            str(r.get("current",  r.current  if not isinstance(r, dict) else 0)),
            str(r.get("power",    r.power    if not isinstance(r, dict) else 0)),
            str(round(float(r.get("energy_wh", r.energy_wh if not isinstance(r, dict) else 0)), 3)),
            str(round(float(r.get("cost_inr",  r.cost_inr  if not isinstance(r, dict) else 0)), 4)),
            str(r.get("power_factor", r.power_factor if not isinstance(r, dict) else 0)),
            _short_alert(r.get("alert", r.alert if not isinstance(r, dict) else "")),
        ])

    col_w = [3.8*cm, 1.5*cm, 1.5*cm, 1.8*cm, 2.2*cm, 1.8*cm, 1.2*cm, 2.2*cm]
    detail_table = Table(table_data, colWidths=col_w, repeatRows=1)
    detail_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0), DARK),
        ("TEXTCOLOR",    (0, 0), (-1, 0), WHITE),
        ("FONTNAME",     (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, 0), 7),
        ("FONTSIZE",     (0, 1), (-1, -1), 7),
        ("ALIGN",        (0, 0), (-1, -1), "CENTER"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, colors.HexColor("#F8FAFC")]),
        ("GRID",         (0, 0), (-1, -1), 0.3, colors.HexColor("#E2E8F0")),
        ("TOPPADDING",   (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 4),
    ]))

    # colour alert column
    for i, row in enumerate(table_data[1:], start=1):
        alert_text = row[-1]
        if "OVERLOAD" in alert_text:
            detail_table.setStyle(TableStyle([("TEXTCOLOR", (-1, i), (-1, i), RED)]))
        elif "HIGH" in alert_text:
            detail_table.setStyle(TableStyle([("TEXTCOLOR", (-1, i), (-1, i), AMBER)]))
        else:
            detail_table.setStyle(TableStyle([("TEXTCOLOR", (-1, i), (-1, i), GREEN)]))

    story.append(detail_table)
    story.append(Spacer(1, 14))

    # ── Footer ────────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=1, color=SLATE, spaceAfter=6))
    story.append(Paragraph(
        "This report was auto-generated by the Smart Home Energy Monitoring System simulation. "
        "Data is simulated for educational and portfolio purposes. "
        "GitHub: github.com/Anupam-Santra",
        ParagraphStyle("footer", parent=styles["Normal"], fontSize=7, textColor=SLATE, alignment=TA_CENTER)
    ))

    doc.build(story)
    return str(out_path)


def _short_alert(alert: str) -> str:
    if "OVERLOAD" in alert:
        return "OVERLOAD"
    if "HIGH" in alert:
        return "HIGH"
    if "STANDBY" in alert:
        return "STANDBY"
    return "NORMAL"
