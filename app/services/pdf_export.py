"""Export a ResumeData to an ATS-friendly single-column PDF using reportlab."""
from __future__ import annotations

import io

from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from app.models import ResumeData


def _styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "name": ParagraphStyle(
            "Name", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=20, leading=24, spaceAfter=2, alignment=TA_LEFT,
        ),
        "headline": ParagraphStyle(
            "Headline", parent=base["Normal"], fontName="Helvetica",
            fontSize=11, leading=14, textColor="#444444", spaceAfter=4,
        ),
        "contact": ParagraphStyle(
            "Contact", parent=base["Normal"], fontName="Helvetica",
            fontSize=9, leading=12, textColor="#555555", spaceAfter=10,
        ),
        "section": ParagraphStyle(
            "Section", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=12, leading=15, textColor="#222222",
            spaceBefore=8, spaceAfter=4, borderPadding=0,
        ),
        "role": ParagraphStyle(
            "Role", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=10.5, leading=13, spaceBefore=4, spaceAfter=1,
        ),
        "meta": ParagraphStyle(
            "Meta", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=9.5, leading=12, textColor="#555555", spaceAfter=3,
        ),
        "bullet": ParagraphStyle(
            "Bullet", parent=base["Normal"], fontName="Helvetica",
            fontSize=10, leading=13, leftIndent=12, bulletIndent=0, spaceAfter=2,
        ),
        "body": ParagraphStyle(
            "Body", parent=base["Normal"], fontName="Helvetica",
            fontSize=10, leading=13, spaceAfter=4,
        ),
    }


def _contact_line(resume: ResumeData) -> str:
    c = resume.contact
    bits = [c.location, c.email, c.phone, c.website, c.linkedin, c.github]
    return " | ".join(b for b in bits if b)


def build_pdf(resume: ResumeData) -> bytes:
    """Render ``resume`` to bytes as an ATS-friendly PDF."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=LETTER,
        leftMargin=0.6 * inch, rightMargin=0.6 * inch,
        topMargin=0.5 * inch, bottomMargin=0.5 * inch,
    )
    s = _styles()
    story: list = []

    story.append(Paragraph(resume.name, s["name"]))
    if resume.headline:
        story.append(Paragraph(resume.headline, s["headline"]))
    contact_line = _contact_line(resume)
    if contact_line:
        story.append(Paragraph(contact_line, s["contact"]))

    if resume.summary:
        story.append(Paragraph("PROFESSIONAL SUMMARY", s["section"]))
        story.append(Paragraph(resume.summary, s["body"]))

    if resume.skills:
        story.append(Paragraph("SKILLS", s["section"]))
        story.append(Paragraph(", ".join(resume.skills), s["body"]))

    if resume.experience:
        story.append(Paragraph("EXPERIENCE", s["section"]))
        for exp in resume.experience:
            head = f"{exp.title} - {exp.company}"
            story.append(Paragraph(head, s["role"]))
            meta = " | ".join(b for b in [exp.location, exp.dates] if b)
            if meta:
                story.append(Paragraph(meta, s["meta"]))
            for b in exp.bullets:
                story.append(Paragraph(f"&bull; {b}", s["bullet"]))

    if resume.projects:
        story.append(Paragraph("PROJECTS", s["section"]))
        for p in resume.projects:
            head = p.name + (f" - <font color='#1155cc'>{p.url}</font>" if p.url else "")
            story.append(Paragraph(head, s["role"]))
            for b in p.bullets:
                story.append(Paragraph(f"&bull; {b}", s["bullet"]))
            if p.tools:
                story.append(Paragraph("Tools: " + ", ".join(p.tools), s["meta"]))

    if resume.education:
        story.append(Paragraph("EDUCATION", s["section"]))
        for e in resume.education:
            head = f"{e.degree} - {e.institution}"
            story.append(Paragraph(head, s["role"]))
            meta = " | ".join(b for b in [e.location, e.dates] if b)
            if meta:
                story.append(Paragraph(meta, s["meta"]))

    if resume.certifications:
        story.append(Paragraph("CERTIFICATIONS", s["section"]))
        for c in resume.certifications:
            line = f"{c.name} - {c.issuer} ({c.date})"
            story.append(Paragraph(line, s["body"]))

    story.append(Spacer(1, 4))
    doc.build(story)
    return buf.getvalue()
