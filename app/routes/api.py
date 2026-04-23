"""HTTP routes: generate resume, score it, export PDF/DOCX."""
from __future__ import annotations

import logging

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import Response

from app.models import GenerateResponse, ResumeData
from app.services.ats_score import compute_ats_score
from app.services.docx_export import build_docx
from app.services.jd_keywords import extract_keywords
from app.services.llm import active_provider, parse_resume, rewrite_for_jd
from app.services.locked_facts import enforce_locked_facts, extract_locked_facts
from app.services.pdf_export import build_pdf
from app.services.resume_parser import extract_text

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["resume"])


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "llm_provider": active_provider()}


@router.post("/generate", response_model=GenerateResponse)
async def generate(
    resume: UploadFile = File(...),
    jd: str = Form(...),
) -> GenerateResponse:
    """Parse an uploaded resume, rewrite it for the JD, return structured output + ATS score."""
    try:
        data = await resume.read()
        raw_text = extract_text(resume.filename or "resume.pdf", data)
        if not raw_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from the resume file.")
        if not jd.strip():
            raise HTTPException(status_code=400, detail="Job description is empty.")

        # Step 1: parse master resume into structured data (verbatim).
        master = parse_resume(raw_text)

        # Step 2: snapshot locked facts.
        locked = extract_locked_facts(master)

        # Step 3: extract JD keywords (rule-based, deterministic).
        keywords = extract_keywords(jd)

        # Step 4: LLM rewrites rewritable sections.
        rewritten = rewrite_for_jd(master, jd, keywords)

        # Step 5: enforce locked facts (overwrite any LLM drift).
        final = enforce_locked_facts(rewritten, locked)

        # Step 6: ATS score.
        score = compute_ats_score(final, keywords)

        return GenerateResponse(
            resume=final,
            ats=score,
            locked_facts=locked,
            jd_keywords=keywords,
        )
    except HTTPException:
        raise
    except Exception as exc:  # pragma: no cover - surfaced to client
        log.exception("generate failed")
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("/export/pdf")
def export_pdf(resume: ResumeData) -> Response:
    """Render a ResumeData as an ATS-friendly PDF."""
    pdf = build_pdf(resume)
    filename = f"{resume.name.replace(' ', '_')}_resume.pdf"
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/export/docx")
def export_docx(resume: ResumeData) -> Response:
    """Render a ResumeData as an ATS-friendly DOCX."""
    docx_bytes = build_docx(resume)
    filename = f"{resume.name.replace(' ', '_')}_resume.docx"
    return Response(
        content=docx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
