"""PDF report generator using ReportLab for downloadable resume analysis reports."""

import os
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from scorer import DISCLAIMER

NAVY = colors.HexColor("#1E293B")
PURPLE = colors.HexColor("#6D28D9")
LIGHT_BG = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")
MUTED = colors.HexColor("#475569")


def _safe(text):
    return escape(str(text or ""))


def generate_pdf_report(analysis_record, comparisons, output_path):
    """Build a structured PDF report for a resume analysis and optional JD comparison."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=0.6 * inch,
        leftMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=20,
        textColor=NAVY,
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=MUTED,
        spaceAfter=12,
    )
    section_style = ParagraphStyle(
        "SectionHeader",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=PURPLE,
        spaceBefore=14,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "BodyTextClean",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13.5,
        textColor=NAVY,
        spaceAfter=4,
    )
    disclaimer_style = ParagraphStyle(
        "Disclaimer",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=12,
        textColor=MUTED,
        backColor=LIGHT_BG,
        borderPadding=6,
        spaceAfter=10,
    )

    extracted = analysis_record.get("extracted_data", {})
    personal = extracted.get("personal_info", {})
    recommendations = analysis_record.get("recommendations", [])

    elements = []
    elements.append(Paragraph("AI Resume Analysis Report", title_style))
    meta_parts = [
        f"Candidate: <b>{_safe(analysis_record.get('candidate_name'))}</b>",
        f"File: {_safe(analysis_record.get('filename'))}",
        f"Analyzed: {_safe(analysis_record.get('created_at'))}",
    ]
    elements.append(Paragraph(" | ".join(meta_parts), subtitle_style))

    contact_parts = []
    if personal.get("email"):
        contact_parts.append(f"Email: {_safe(personal['email'])}")
    if personal.get("phone"):
        contact_parts.append(f"Phone: {_safe(personal['phone'])}")
    if personal.get("linkedin"):
        contact_parts.append(f"LinkedIn: {_safe(personal['linkedin'])}")
    if personal.get("github"):
        contact_parts.append(f"GitHub: {_safe(personal['github'])}")
    if contact_parts:
        elements.append(Paragraph(" • ".join(contact_parts), body_style))

    elements.append(Spacer(1, 6))
    elements.append(
        Paragraph(
            f"<b>Overall Resume Score: {analysis_record.get('overall_score', 0)} / 100</b>",
            ParagraphStyle(
                "ScoreHighlight",
                parent=styles["Heading2"],
                fontSize=14,
                textColor=NAVY,
                spaceAfter=6,
            ),
        )
    )
    elements.append(Paragraph(_safe(DISCLAIMER), disclaimer_style))

    # Score Breakdown Table
    elements.append(Paragraph("Score Breakdown", section_style))
    score_rows = [
        ["Category", "Score", "Max Score"],
        ["Technical Skills", str(analysis_record.get("skills_score", 0)), "25"],
        ["Education", str(analysis_record.get("education_score", 0)), "15"],
        ["Projects", str(analysis_record.get("projects_score", 0)), "20"],
        ["Experience & Internships", str(analysis_record.get("experience_score", 0)), "20"],
        ["Certifications & Awards", str(analysis_record.get("certifications_score", 0)), "10"],
        ["Formatting & Completeness", str(analysis_record.get("formatting_score", 0)), "10"],
    ]
    score_table = Table(score_rows, colWidths=[3.5 * inch, 1.5 * inch, 1.5 * inch])
    score_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                ("ALIGN", (1, 0), (-1, -1), "CENTER"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(score_table)

    # Skills
    elements.append(Paragraph("Extracted Skills", section_style))
    skills = extracted.get("technical_skills", [])
    prog_langs = extracted.get("programming_languages", [])
    elements.append(
        Paragraph(
            f"<b>Programming Languages:</b> {_safe(', '.join(prog_langs) if prog_langs else 'None detected')}",
            body_style,
        )
    )
    elements.append(
        Paragraph(
            f"<b>All Technical Skills ({len(skills)}):</b> {_safe(', '.join(skills) if skills else 'None detected')}",
            body_style,
        )
    )

    # Education & Experience
    elements.append(Paragraph("Education", section_style))
    edu_items = extracted.get("education", {}).get("items", [])
    if edu_items:
        for item in edu_items[:6]:
            elements.append(Paragraph(f"• {_safe(item)}", body_style))
    else:
        elements.append(Paragraph("No structured education details detected.", body_style))

    elements.append(Paragraph("Experience & Internships", section_style))
    exp_items = extracted.get("experience", {}).get("items", [])
    if exp_items:
        for item in exp_items[:6]:
            elements.append(Paragraph(f"• {_safe(item)}", body_style))
    else:
        elements.append(Paragraph("No internship or work experience entries detected.", body_style))

    # Latest Job Description Comparison
    if comparisons:
        latest = comparisons[0]
        elements.append(Paragraph("Job Description Compatibility", section_style))
        elements.append(
            Paragraph(
                f"<b>Target Role:</b> {_safe(latest.get('job_title'))} &nbsp;|&nbsp; "
                f"<b>Compatibility:</b> {latest.get('compatibility_score', 0)}% &nbsp;|&nbsp; "
                f"<b>TF-IDF Similarity:</b> {latest.get('tfidf_similarity', 0)}%",
                body_style,
            )
        )
        matched = latest.get("matched_skills", [])
        missing = latest.get("missing_skills", [])
        elements.append(
            Paragraph(
                f"<b>Matched Skills ({len(matched)}):</b> {_safe(', '.join(matched) if matched else 'None')}",
                body_style,
            )
        )
        elements.append(
            Paragraph(
                f"<b>Missing Skills ({len(missing)}):</b> {_safe(', '.join(missing) if missing else 'None')}",
                body_style,
            )
        )

    # Recommendations
    elements.append(Paragraph("Improvement Recommendations", section_style))
    for rec in recommendations:
        elements.append(
            Paragraph(
                f"<b>[{_safe(rec.get('priority', 'Medium'))}] {_safe(rec.get('title'))}</b> "
                f"({_safe(rec.get('category'))}): {_safe(rec.get('detail'))}",
                body_style,
            )
        )

    doc.build(elements)
    return output_path
