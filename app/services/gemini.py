"""Google Gemini client: parse master resume into structured JSON and
rewrite it to match a Job Description while preserving locked facts.
"""
from __future__ import annotations

import json
import logging
import os
import re
from typing import Any

import google.generativeai as genai

from app.models import ResumeData

log = logging.getLogger(__name__)

DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-1.5-flash")


def _configure() -> None:
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError(
            "GEMINI_API_KEY env var is not set. Get a free key at "
            "https://aistudio.google.com/app/apikey"
        )
    genai.configure(api_key=key)


def _call_json(prompt: str, *, model: str = DEFAULT_MODEL) -> dict[str, Any]:
    """Call Gemini with JSON-mode output and return the parsed dict."""
    _configure()
    m = genai.GenerativeModel(
        model,
        generation_config={
            "response_mime_type": "application/json",
            "temperature": 0.4,
        },
    )
    resp = m.generate_content(prompt)
    text = resp.text or ""
    # Be resilient to fences Gemini occasionally adds even in JSON mode.
    text = re.sub(r"^```(?:json)?\s*", "", text.strip())
    text = re.sub(r"\s*```$", "", text.strip())
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        log.warning("Gemini returned non-JSON payload; raw=%r", text[:500])
        raise RuntimeError(f"Gemini returned invalid JSON: {exc}") from exc


PARSE_PROMPT = """You are a strict resume parser. Convert the following resume text into the
JSON schema below. Extract facts exactly as written - do NOT rewrite, rephrase, or invent
anything. If a field is missing, use an empty string or empty list.

Schema:
{{
  "name": "string",
  "headline": "string (the role/title displayed under the name, e.g. 'Full Stack Developer'; empty if none)",
  "contact": {{
    "email": "string", "phone": "string", "location": "string",
    "website": "string", "linkedin": "string", "github": "string"
  }},
  "summary": "string (the professional summary paragraph, verbatim)",
  "skills": ["list of skills/tech exactly as listed"],
  "experience": [
    {{"company": "string", "title": "string", "dates": "string",
      "location": "string", "bullets": ["verbatim bullet", ...]}}
  ],
  "projects": [
    {{"name": "string", "url": "string",
      "bullets": ["verbatim bullet", ...],
      "tools": ["list of tools/tech mentioned"]}}
  ],
  "education": [
    {{"institution": "string", "degree": "string", "dates": "string", "location": "string"}}
  ],
  "certifications": [
    {{"name": "string", "issuer": "string", "date": "string"}}
  ]
}}

Rules:
- Preserve the original wording verbatim in bullets and summary.
- Preserve employment and education dates exactly as written (e.g. "Jan 2024 - Present").
- Separate multi-line bullets correctly; one bullet = one string.
- If contact fields (email, phone, linkedin, github, website) appear inline, split them.
- Return ONLY the JSON, no markdown, no preface.

Resume text:
---
{resume_text}
---
"""


REWRITE_PROMPT = """You are an expert ATS resume writer. Rewrite the resume below to match the
Job Description (JD) for maximum keyword match. Follow these RULES STRICTLY:

HARD RULES (must never be violated):
1. Preserve these LOCKED facts EXACTLY as given - never change their spelling, order,
   or content:
   - name
   - contact (all fields)
   - every company name in experience
   - every institution name in education
   - every date string in experience/education/certifications
   - every project name and URL
   - every certification name/issuer/date
2. Do NOT invent experience, jobs, companies, certifications, or clearances the person
   doesn't have. If the JD requires a cert/clearance/degree the person lacks, do NOT
   add it. Simply tailor what they actually have toward the JD.
3. Keep bullets truthful. You may reframe the same accomplishment using the JD's
   vocabulary, but do not claim new technologies, tools, or outcomes.

REWRITE TASKS (apply these to rewritable fields only):
- headline: concise role title aligned with the JD if and only if it is a truthful
  extension of the person's current role (otherwise leave unchanged).
- summary: 2-4 sentences, weave JD keywords naturally, highlight the candidate's
  actual experience that maps to the JD.
- skills: reorder and augment with JD keywords THAT THE CANDIDATE LEGITIMATELY HAS
  (visible in bullets/projects). Do not invent skills.
- experience.title: keep truthful; you may tighten ("Full-Stack Developer Trainee"
  -> "Full-Stack Developer" is fine if accurate, "DBA" is NOT fine if they are not
  a DBA). If unsure, leave as-is.
- experience.bullets: rewrite each bullet to surface JD keywords that truthfully
  apply. Keep length similar. Start with a strong action verb.
- projects.bullets: same rules as experience bullets.
- projects.tools: include JD-relevant tools that truly appear in the project.

OUTPUT:
Return ONLY the rewritten ResumeData as JSON matching this schema:
{{
  "name": "<LOCKED>",
  "headline": "...",
  "contact": {{"email": "<LOCKED>", "phone": "<LOCKED>", "location": "<LOCKED>",
               "website": "<LOCKED>", "linkedin": "<LOCKED>", "github": "<LOCKED>"}},
  "summary": "...",
  "skills": ["..."],
  "experience": [
    {{"company": "<LOCKED>", "title": "...", "dates": "<LOCKED>",
      "location": "<LOCKED>", "bullets": ["..."]}}
  ],
  "projects": [
    {{"name": "<LOCKED>", "url": "<LOCKED>", "bullets": ["..."], "tools": ["..."]}}
  ],
  "education": [
    {{"institution": "<LOCKED>", "degree": "<LOCKED>", "dates": "<LOCKED>",
      "location": "<LOCKED>"}}
  ],
  "certifications": [
    {{"name": "<LOCKED>", "issuer": "<LOCKED>", "date": "<LOCKED>"}}
  ]
}}

Replace <LOCKED> markers with the exact input values. Everything else may be rewritten.

STRICT keywords to try to cover in skills/bullets (in priority order):
{keywords}

JOB DESCRIPTION:
---
{jd}
---

MASTER RESUME (JSON):
---
{resume_json}
---
"""


def parse_resume(resume_text: str) -> ResumeData:
    """Use Gemini to convert raw resume text into structured ResumeData (verbatim)."""
    data = _call_json(PARSE_PROMPT.format(resume_text=resume_text))
    return ResumeData.model_validate(data)


def rewrite_for_jd(
    resume: ResumeData,
    jd: str,
    keywords: list[str],
) -> ResumeData:
    """Use Gemini to rewrite rewritable sections of ``resume`` for ``jd``."""
    prompt = REWRITE_PROMPT.format(
        keywords="\n".join(f"- {k}" for k in keywords),
        jd=jd,
        resume_json=resume.model_dump_json(indent=2),
    )
    data = _call_json(prompt)
    rewritten = ResumeData.model_validate(data)
    return rewritten
