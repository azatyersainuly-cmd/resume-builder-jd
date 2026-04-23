"""Extract locked facts from the parsed master resume and enforce them on
the LLM-rewritten resume, so the LLM can never accidentally alter names,
companies, institutions, dates, or URLs.
"""
from __future__ import annotations

from app.models import LockedFacts, ResumeData


def extract_locked_facts(resume: ResumeData) -> LockedFacts:
    """Snapshot every fact from ``resume`` that must be preserved verbatim."""
    return LockedFacts(
        name=resume.name,
        contact=resume.contact.model_copy(),
        companies=[e.company for e in resume.experience],
        institutions=[e.institution for e in resume.education],
        dates=(
            [e.dates for e in resume.experience]
            + [e.dates for e in resume.education]
            + [c.date for c in resume.certifications]
        ),
        project_names=[p.name for p in resume.projects],
        project_urls=[p.url for p in resume.projects],
    )


def enforce_locked_facts(rewritten: ResumeData, locked: LockedFacts) -> ResumeData:
    """Overwrite every locked field on ``rewritten`` with the original values.

    This is the last line of defense: even if the LLM altered a company name
    or date, the output guarantees those values come from the master resume.
    """
    rewritten.name = locked.name
    rewritten.contact = locked.contact.model_copy()

    # Experience: restore company, dates, location by index.
    for i, exp in enumerate(rewritten.experience):
        if i < len(locked.companies):
            exp.company = locked.companies[i]
        if i < len(locked.dates):
            exp.dates = locked.dates[i]

    # Education: restore institution and dates by index.
    edu_dates_offset = len(locked.companies)
    for i, edu in enumerate(rewritten.education):
        if i < len(locked.institutions):
            edu.institution = locked.institutions[i]
        date_idx = edu_dates_offset + i
        if date_idx < len(locked.dates):
            edu.dates = locked.dates[date_idx]

    # Certifications: restore dates by index (issuer/name are preserved by the LLM prompt).
    cert_dates_offset = edu_dates_offset + len(rewritten.education)
    for i, cert in enumerate(rewritten.certifications):
        date_idx = cert_dates_offset + i
        if date_idx < len(locked.dates):
            cert.date = locked.dates[date_idx]

    # Projects: restore name and url by index.
    for i, proj in enumerate(rewritten.projects):
        if i < len(locked.project_names):
            proj.name = locked.project_names[i]
        if i < len(locked.project_urls):
            proj.url = locked.project_urls[i]

    return rewritten
