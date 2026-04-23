"""Export a ResumeData to an ATS-friendly single-column DOCX using python-docx."""
from __future__ import annotations

import io

from docx import Document
from docx.shared import Pt, RGBColor

from app.models import ResumeData


def _section_header(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    run = p.add_run(text.upper())
    run.bold = True
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(0x22, 0x22, 0x22)


def _contact_line(resume: ResumeData) -> str:
    c = resume.contact
    bits = [c.location, c.email, c.phone, c.website, c.linkedin, c.github]
    return " | ".join(b for b in bits if b)


def build_docx(resume: ResumeData) -> bytes:
    """Render ``resume`` to bytes as an ATS-friendly DOCX."""
    doc = Document()

    # Narrow margins for ATS-friendly single column
    for section in doc.sections:
        section.left_margin = section.right_margin = Pt(54)
        section.top_margin = section.bottom_margin = Pt(36)

    # Name
    name_p = doc.add_paragraph()
    run = name_p.add_run(resume.name)
    run.bold = True
    run.font.size = Pt(20)

    # Headline
    if resume.headline:
        headline_p = doc.add_paragraph()
        hr = headline_p.add_run(resume.headline)
        hr.font.size = Pt(11)
        hr.font.color.rgb = RGBColor(0x44, 0x44, 0x44)

    contact = _contact_line(resume)
    if contact:
        cp = doc.add_paragraph()
        cr = cp.add_run(contact)
        cr.font.size = Pt(9)
        cr.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    if resume.summary:
        _section_header(doc, "Professional Summary")
        doc.add_paragraph(resume.summary)

    if resume.skills:
        _section_header(doc, "Skills")
        doc.add_paragraph(", ".join(resume.skills))

    if resume.experience:
        _section_header(doc, "Experience")
        for exp in resume.experience:
            p = doc.add_paragraph()
            r = p.add_run(f"{exp.title} - {exp.company}")
            r.bold = True
            r.font.size = Pt(10.5)
            meta_parts = [exp.location, exp.dates]
            meta = " | ".join(b for b in meta_parts if b)
            if meta:
                mp = doc.add_paragraph()
                mr = mp.add_run(meta)
                mr.italic = True
                mr.font.size = Pt(9.5)
                mr.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
            for b in exp.bullets:
                doc.add_paragraph(b, style="List Bullet")

    if resume.projects:
        _section_header(doc, "Projects")
        for p in resume.projects:
            para = doc.add_paragraph()
            head = p.name + (f" - {p.url}" if p.url else "")
            r = para.add_run(head)
            r.bold = True
            r.font.size = Pt(10.5)
            for b in p.bullets:
                doc.add_paragraph(b, style="List Bullet")
            if p.tools:
                tp = doc.add_paragraph()
                tr = tp.add_run("Tools: " + ", ".join(p.tools))
                tr.italic = True
                tr.font.size = Pt(9.5)

    if resume.education:
        _section_header(doc, "Education")
        for e in resume.education:
            p = doc.add_paragraph()
            r = p.add_run(f"{e.degree} - {e.institution}")
            r.bold = True
            r.font.size = Pt(10.5)
            meta_parts = [e.location, e.dates]
            meta = " | ".join(b for b in meta_parts if b)
            if meta:
                mp = doc.add_paragraph()
                mr = mp.add_run(meta)
                mr.italic = True
                mr.font.size = Pt(9.5)

    if resume.certifications:
        _section_header(doc, "Certifications")
        for c in resume.certifications:
            doc.add_paragraph(f"{c.name} - {c.issuer} ({c.date})")

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
