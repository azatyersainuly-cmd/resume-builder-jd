from app.models import (
    CertificationItem,
    Contact,
    EducationItem,
    ExperienceItem,
    ProjectItem,
    ResumeData,
)
from app.services.docx_export import build_docx
from app.services.pdf_export import build_pdf


def _r() -> ResumeData:
    return ResumeData(
        name="Jane Doe",
        headline="Software Engineer",
        contact=Contact(email="j@x.com", phone="555", location="NYC"),
        summary="Experienced engineer.",
        skills=["Python", "AWS"],
        experience=[
            ExperienceItem(
                company="Acme", title="Engineer", dates="2020-2024",
                bullets=["Did stuff.", "Did more stuff."],
            )
        ],
        projects=[
            ProjectItem(name="Thing", url="https://ex.com", bullets=["built it"], tools=["Go"])
        ],
        education=[
            EducationItem(institution="State U", degree="BSc CS", dates="2016-2020"),
        ],
        certifications=[
            CertificationItem(name="AWS SAA", issuer="Amazon", date="2024"),
        ],
    )


def test_pdf_export_returns_bytes() -> None:
    pdf = build_pdf(_r())
    assert pdf.startswith(b"%PDF-")
    assert len(pdf) > 1000


def test_docx_export_returns_bytes() -> None:
    # DOCX is a ZIP file - starts with "PK".
    data = build_docx(_r())
    assert data.startswith(b"PK")
    assert len(data) > 1000
