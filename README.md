# Resume Builder for Job Descriptions (ATS-Optimized)

A fast, **free** resume builder that rewrites an existing resume to match a specific Job Description (JD) for maximum ATS (Applicant Tracking System) keyword match, while **preserving names, company names, and employment dates verbatim**.

## Features

- **Locked facts preserved**: name, contact info, company names, institution names, employment start/end dates, project URLs are copied verbatim from your master resume and never rewritten.
- **JD-aware rewrite**: summary, job titles, bullet points, skills, project descriptions are reworded to mirror the JD's keywords.
- **Free LLM**: uses Google Gemini free tier (`gemini-1.5-flash`) — up to 1,500 requests/day at $0.
- **ATS score**: keyword-coverage percentage shown before export; one-click regenerate with stricter keyword injection if below 90%.
- **Export**: ATS-friendly single-column **PDF** and **DOCX**.
- **Throughput**: ~5–10s per resume → 200–300/day is trivial.
- **Honest**: never fabricates experience, clearance, or certifications — only reframes real content.

## Quick start (local)

```bash
uv sync  # or: pip install -e ".[dev]"
export GEMINI_API_KEY="your-free-key-from-https://aistudio.google.com/app/apikey"
uvicorn app.main:app --reload
```

Open http://localhost:8000

## API

- `POST /api/generate` — form fields: `resume` (PDF file), `jd` (string)
- `POST /api/export/pdf` — body: `ResumeData` JSON → returns PDF
- `POST /api/export/docx` — body: `ResumeData` JSON → returns DOCX
- `GET /api/health` — health check

## Ethics

This tool only reframes **real experience** using keywords from the JD. It does **not** invent job titles, skills, certifications, or clearances. If the JD requires something you don't have (e.g. active Secret Clearance, specific certifications, minimum years of experience), no amount of rewriting will clear that bar honestly.

## License

MIT
