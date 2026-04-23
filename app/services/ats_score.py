"""Compute ATS keyword-coverage score for a generated resume against a JD."""
from __future__ import annotations

from app.models import ATSScore, ResumeData


def _resume_text(resume: ResumeData) -> str:
    """Flatten a ResumeData into a single lowercased string for keyword search."""
    parts: list[str] = [resume.name, resume.headline, resume.summary]
    parts.extend(resume.skills)
    for exp in resume.experience:
        parts.extend([exp.title, exp.company, exp.dates, exp.location])
        parts.extend(exp.bullets)
    for p in resume.projects:
        parts.extend([p.name, p.url])
        parts.extend(p.bullets)
        parts.extend(p.tools)
    for e in resume.education:
        parts.extend([e.institution, e.degree, e.dates, e.location])
    for c in resume.certifications:
        parts.extend([c.name, c.issuer, c.date])
    return " ".join(parts).lower()


def compute_ats_score(resume: ResumeData, jd_keywords: list[str]) -> ATSScore:
    """Return a 0-100 ATS keyword coverage score and matched/missing lists."""
    if not jd_keywords:
        return ATSScore(score=0.0, matched_keywords=[], missing_keywords=[], total_keywords=0)
    flat = _resume_text(resume)
    matched: list[str] = []
    missing: list[str] = []
    for kw in jd_keywords:
        if kw.lower() in flat:
            matched.append(kw)
        else:
            missing.append(kw)
    score = round(100.0 * len(matched) / len(jd_keywords), 1)
    return ATSScore(
        score=score,
        matched_keywords=matched,
        missing_keywords=missing,
        total_keywords=len(jd_keywords),
    )
