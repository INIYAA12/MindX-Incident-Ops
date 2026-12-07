"""PDF Incident Report Generation Service using ReportLab.

Section 6 & 9 Compliance:
- Print-friendly light background (pure white / light slate), saving ink and maximizing readability.
- Professional typography with clear headings, metadata grids, tables, and command blocks.
- Includes all required sections:
  1. Incident Metadata & Problem Identified
  2. Telemetry & Apache Log Evidence Table
  3. Likely Root Cause & Alternative Plausible Hypotheses
  4. Immediate Actions
  5. Step-by-Step Resolution with diagnostic vs state-modifying flags & what-if-differs fallbacks
  6. Permanent Fix
  7. Verification Steps with Measurable SLA Criteria
  8. Prevention Recommendations
  9. Expected Outcome
  10. Risk and Rollback Notes
- Running header and page-numbered footer ("Page X of Y").
- Works 100% locally with zero external API dependencies.
"""

import io
from datetime import datetime
from typing import Dict, Any, List

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
    HRFlowable
)
from reportlab.pdfgen import canvas


class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas to dynamically compute and draw total page count ('Page X of Y')."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count: int):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))

        # Running header (pages 2+)
        if self._pageNumber > 1:
            self.drawString(54, letter[1] - 36, "MindX Incident Ops — Post-Mortem Report")
            self.drawRightString(letter[0] - 54, letter[1] - 36, "CONFIDENTIAL — SRE OPERATIONS")
            self.setStrokeColor(colors.HexColor("#E2E8F0"))
            self.setLineWidth(0.5)
            self.line(54, letter[1] - 42, letter[0] - 54, letter[1] - 42)

        # Running footer
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawString(54, 32, "MindX AI-Powered Exam Portal Incident Management Platform")
        self.drawRightString(letter[0] - 54, 32, page_str)
        self.setStrokeColor(colors.HexColor("#E2E8F0"))
        self.setLineWidth(0.5)
        self.line(54, 44, letter[0] - 54, 44)

        self.restoreState()


def generate_incident_report_pdf(report: Dict[str, Any]) -> bytes:
    """Renders a complete, professional PDF document from an incident report dictionary."""
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom Typography Styles
    brand_title_style = ParagraphStyle(
        "BrandTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#0F172A")
    )

    subtitle_style = ParagraphStyle(
        "BrandSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#64748B")
    )

    h1_style = ParagraphStyle(
        "Heading1_Custom",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#0891B2"),
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        "Body_Custom",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=6
    )

    code_style = ParagraphStyle(
        "CodeBlock",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#0F172A")
    )

    story = []

    # 1. Document Header Banner
    story.append(Paragraph("MindX Incident Ops — Post-Mortem Report", brand_title_style))
    story.append(Paragraph(
        "AI-Powered Exam Portal Slowdown Root-Cause Analysis • Operational SRE Incident Record",
        subtitle_style
    ))
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#0891B2"), spaceAfter=12))

    # 2. Executive Metadata Box
    inc_id = report.get("incident_id", "N/A")
    sev = report.get("severity", "Warning").capitalize()
    status = report.get("status", "Investigating").capitalize()
    gen_at = report.get("generated_at", datetime.now().isoformat()).replace("T", " ")[:19]
    engine = report.get("ai_engine", "MindX Engine")
    cause = report.get("likely_root_cause", report.get("predicted_root_cause", "Normal")).split(".")[0]
    affected = report.get("affected_functionality", "Exam Question Navigation & Submission API")

    meta_data = [
        [
            Paragraph("<b>Incident ID:</b>", body_style),
            Paragraph(f"<font color='#0891B2'><b>{inc_id}</b></font>", body_style),
            Paragraph("<b>Severity:</b>", body_style),
            Paragraph(f"<b>{sev}</b>", body_style)
        ],
        [
            Paragraph("<b>Status:</b>", body_style),
            Paragraph(f"<b>{status}</b>", body_style),
            Paragraph("<b>Generated:</b>", body_style),
            Paragraph(gen_at, body_style)
        ],
        [
            Paragraph("<b>Primary Cause:</b>", body_style),
            Paragraph(f"<b>{cause}</b>", body_style),
            Paragraph("<b>AI Engine:</b>", body_style),
            Paragraph(engine, body_style)
        ],
        [
            Paragraph("<b>Affected Scope:</b>", body_style),
            Paragraph(f"<b>{affected}</b>", body_style),
            Paragraph("<b>Confidence:</b>", body_style),
            Paragraph(f"{(report.get('confidence_score', 0.85)*100):.1f}%" if report.get('confidence_score') else "Rule Grounded", body_style)
        ]
    ]

    meta_table = Table(meta_data, colWidths=[90, 160, 80, 174])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ('BOX', (0, 0), (-1, -1), 0.75, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 10))

    # 3. Problem Identified
    story.append(Paragraph("1. Problem Identified & Affected Scope", h1_style))
    prob_text = report.get("problem_identified") or report.get("executive_summary") or "Slowdown reported in exam session."
    story.append(Paragraph(prob_text, body_style))
    story.append(Spacer(1, 6))

    # 4. Telemetry & Log Evidence Table
    story.append(Paragraph("2. Empirical Telemetry & Apache Access Log Evidence", h1_style))
    evidence_items = report.get("evidence") or report.get("telemetry_evidence") or []
    
    if evidence_items:
        table_rows = [
            [
                Paragraph("<b>Observed Metric</b>", body_style),
                Paragraph("<b>Observed Value</b>", body_style),
                Paragraph("<b>Threshold</b>", body_style),
                Paragraph("<b>Technical Analysis</b>", body_style)
            ]
        ]
        for ev in evidence_items:
            obs_val = ev.get("observed_value")
            thresh_val = ev.get("threshold")
            obs_str = str(obs_val) if obs_val is not None else "Unavailable"
            thresh_str = str(thresh_val) if thresh_val is not None else "Unavailable"
            
            table_rows.append([
                Paragraph(f"<font color='#0891B2'><b>{ev.get('metric', '').replace('_', ' ')}</b></font>", body_style),
                Paragraph(obs_str, body_style),
                Paragraph(thresh_str, body_style),
                Paragraph(ev.get("explanation", ""), body_style)
            ])
        
        ev_table = Table(table_rows, colWidths=[110, 80, 75, 239])
        ev_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
            ('BOX', (0, 0), (-1, -1), 0.75, colors.HexColor("#CBD5E1")),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(ev_table)
    else:
        story.append(Paragraph("All recorded telemetry metrics remained within acceptable SLA thresholds.", body_style))

    # Correlated Apache Log Evidence
    log_evidence = report.get("log_evidence", [])
    if log_evidence:
        story.append(Spacer(1, 6))
        story.append(Paragraph("<b>Correlated Server Log Entries:</b>", body_style))
        log_rows = [
            [
                Paragraph("<b>Time</b>", body_style),
                Paragraph("<b>Method & Endpoint</b>", body_style),
                Paragraph("<b>Status</b>", body_style),
                Paragraph("<b>Latency</b>", body_style),
                Paragraph("<b>Client IP</b>", body_style)
            ]
        ]
        for l in log_evidence[:4]:
            stat_color = "#DC2626" if l.get("status_code", 200) >= 400 else "#16A34A"
            log_rows.append([
                Paragraph(l.get("timestamp_iso", "")[-8:], body_style),
                Paragraph(f"{l.get('http_method', 'POST')} {l.get('endpoint', '')}", body_style),
                Paragraph(f"<font color='{stat_color}'><b>{l.get('status_code', 200)}</b></font>", body_style),
                Paragraph(f"{l.get('response_time_ms', 0)}ms", body_style),
                Paragraph(l.get("client_ip", "10.0.0.1"), body_style)
            ])
        log_table = Table(log_rows, colWidths=[65, 190, 60, 65, 124])
        log_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#F8FAFC")),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#F1F5F9")),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        story.append(log_table)

    story.append(Spacer(1, 8))

    # 5. Likely Root Cause & Alternative Hypotheses
    story.append(Paragraph("3. Likely Root Cause & Alternative Hypotheses", h1_style))
    likely_cause = report.get("likely_root_cause") or report.get("root_cause_diagnosis") or "Operational baseline."
    conf_score = report.get("confidence_score")
    conf_str = f" [ML Calibrated Confidence: {conf_score*100:.1f}%]" if conf_score else ""
    story.append(Paragraph(f"<b>Suspected Root Cause (Hypothesis):</b> {likely_cause}{conf_str}", body_style))

    alt_causes = report.get("alternative_hypotheses", [])
    if alt_causes:
        alt_texts = [f"• <b>{a.get('hypothesis', a.get('cause', ''))}</b> ({(a.get('confidence', 0)*100):.1f}% overlap): {a.get('rationale', 'Secondary probability detected.')}" for a in alt_causes]
        for at in alt_texts:
            story.append(Paragraph(at, body_style))
    story.append(Spacer(1, 6))

    # 6. Immediate Mitigation Actions
    story.append(Paragraph("4. Prioritized Immediate Mitigation Actions", h1_style))
    actions = report.get("immediate_actions") or report.get("remediation_roadmap") or []
    for act in actions:
        story.append(Paragraph(f"• {act}", body_style))
    story.append(Spacer(1, 6))

    # 7. Step-by-Step Resolution
    story.append(Paragraph("5. Step-by-Step Troubleshooting & Resolution Instructions", h1_style))
    steps = report.get("step_by_step_resolution", [])
    if steps:
        for s in steps:
            step_num = s.get("step_number", 1)
            title = s.get("title", "")
            action = s.get("action", "")
            cmd = s.get("command")
            is_ro = s.get("is_read_only", True)
            expected = s.get("expected_result", "")
            what_if = s.get("what_if_differs", "")
            risk = s.get("risk_level", "Low")
            env = s.get("environment", "Linux / Container")

            ro_badge = "<font color='#0891B2'>[READ-ONLY DIAGNOSTIC]</font>" if is_ro else "<font color='#D97706'>[STATE MODIFYING]</font>"
            story.append(Paragraph(f"<b>Step {step_num}: {title}</b> {ro_badge} (Risk: {risk} • Env: {env})", body_style))
            story.append(Paragraph(action, body_style))

            if cmd:
                cmd_table = Table([[Paragraph(f"<code>$ {cmd}</code>", code_style)]], colWidths=[504])
                cmd_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F1F5F9")),
                    ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ('TOPPADDING', (0, 0), (-1, -1), 4),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                    ('LEFTPADDING', (0, 0), (-1, -1), 8),
                ]))
                story.append(cmd_table)
            
            if expected:
                story.append(Paragraph(f"<i>Expected Result:</i> {expected}", subtitle_style))
            if what_if:
                story.append(Paragraph(f"<i>If Result Differs:</i> {what_if}", subtitle_style))
            story.append(Spacer(1, 4))
    story.append(Spacer(1, 6))

    # 8. Permanent Fix & Verification
    story.append(Paragraph("6. Recommended Permanent Architectural Fix", h1_style))
    perm_fix = report.get("permanent_fix", "Maintain cluster auto-scaling.")
    story.append(Paragraph(perm_fix, body_style))
    story.append(Spacer(1, 6))

    # 9. Verification Steps with Measurable Criteria
    story.append(Paragraph("7. How to Verify the Fix (Measurable SLA Criteria)", h1_style))
    verify_criteria = report.get("how_to_verify_fix", [])
    if verify_criteria:
        v_rows = [
            [
                Paragraph("<b>Metric / Indicator</b>", body_style),
                Paragraph("<b>Target SLA Value</b>", body_style),
                Paragraph("<b>Observed Pre-Fix</b>", body_style),
                Paragraph("<b>Verification Status</b>", body_style)
            ]
        ]
        for v in verify_criteria:
            v_rows.append([
                Paragraph(v.get("metric", "").replace("_", " "), body_style),
                Paragraph(f"<font color='#16A34A'><b>{v.get('target_value', '')}</b></font>", body_style),
                Paragraph(v.get("current_value", ""), body_style),
                Paragraph(v.get("status", "pending").capitalize(), body_style)
            ])
        v_table = Table(v_rows, colWidths=[140, 120, 120, 124])
        v_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#F8FAFC")),
            ('BOX', (0, 0), (-1, -1), 0.75, colors.HexColor("#CBD5E1")),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        story.append(v_table)
    story.append(Spacer(1, 6))

    # 10. Prevention, Expected Outcome, Risk & Rollback Notes
    story.append(Paragraph("8. Prevention & Hardening Recommendations", h1_style))
    prevention = report.get("prevention", [])
    for p in prevention:
        story.append(Paragraph(f"• {p}", body_style))
    story.append(Spacer(1, 6))

    story.append(Paragraph("9. Expected Outcome & Performance Recovery", h1_style))
    story.append(Paragraph(report.get("expected_outcome", "Portal performance restored."), body_style))
    story.append(Spacer(1, 6))

    story.append(Paragraph("10. Risk, Prerequisites & Rollback Safeguards", h1_style))
    story.append(Paragraph(report.get("risk_and_rollback_notes", "Standard operational procedures apply."), body_style))

    # Build the PDF using NumberedCanvas
    doc.build(story, canvasmaker=NumberedCanvas)

    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
