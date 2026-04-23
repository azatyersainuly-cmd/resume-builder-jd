"""Pydantic models representing structured resume data."""
from __future__ import annotations

from pydantic import BaseModel, Field


class Contact(BaseModel):
    """Contact information - all fields are LOCKED (copied verbatim from the master resume)."""

    email: str = ""
    phone: str = ""
    location: str = ""
    website: str = ""
    linkedin: str = ""
    github: str = ""


class ExperienceItem(BaseModel):
    """A single work experience entry.

    Locked fields (never rewritten): company, dates.
    Rewritable fields (tailored to the JD): title, bullets.
    """

    company: str  # LOCKED
    dates: str  # LOCKED
    location: str = ""  # LOCKED
    title: str  # rewritable (generic titles may be slightly reframed)
    bullets: list[str] = Field(default_factory=list)  # rewritable


class ProjectItem(BaseModel):
    """A single project entry.

    Locked fields: name, url.
    Rewritable fields: description (bullets), tools.
    """

    name: str  # LOCKED
    url: str = ""  # LOCKED
    bullets: list[str] = Field(default_factory=list)  # rewritable
    tools: list[str] = Field(default_factory=list)  # rewritable


class EducationItem(BaseModel):
    """Education entry. Locked: institution, degree, dates."""

    institution: str  # LOCKED
    degree: str  # LOCKED
    dates: str  # LOCKED
    location: str = ""  # LOCKED


class CertificationItem(BaseModel):
    """Certification entry. Locked: name, issuer, date."""

    name: str  # LOCKED
    issuer: str  # LOCKED
    date: str  # LOCKED


class ResumeData(BaseModel):
    """Complete structured resume."""

    name: str  # LOCKED
    headline: str = ""  # rewritable
    contact: Contact
    summary: str = ""  # rewritable
    skills: list[str] = Field(default_factory=list)  # rewritable
    experience: list[ExperienceItem] = Field(default_factory=list)
    projects: list[ProjectItem] = Field(default_factory=list)
    education: list[EducationItem] = Field(default_factory=list)
    certifications: list[CertificationItem] = Field(default_factory=list)


class LockedFacts(BaseModel):
    """All facts that must be preserved verbatim in the output.

    These are extracted from the master resume and re-injected after rewriting
    to guarantee they are never altered by the LLM.
    """

    name: str
    contact: Contact
    companies: list[str] = Field(default_factory=list)
    institutions: list[str] = Field(default_factory=list)
    dates: list[str] = Field(default_factory=list)
    project_names: list[str] = Field(default_factory=list)
    project_urls: list[str] = Field(default_factory=list)


class ATSScore(BaseModel):
    """Breakdown of ATS keyword-coverage against the JD."""

    score: float  # 0 - 100
    matched_keywords: list[str]
    missing_keywords: list[str]
    total_keywords: int


class GenerateResponse(BaseModel):
    resume: ResumeData
    ats: ATSScore
    locked_facts: LockedFacts
    jd_keywords: list[str]
