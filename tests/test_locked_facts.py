from app.models import (
    CertificationItem,
    Contact,
    EducationItem,
    ExperienceItem,
    ProjectItem,
    ResumeData,
)
from app.services.locked_facts import enforce_locked_facts, extract_locked_facts


def _resume() -> ResumeData:
    return ResumeData(
        name="Anass Outiskte",
        headline="Full Stack Developer",
        contact=Contact(
            email="outiskteanas@gmail.com",
            phone="+212 6 38 81 87 64",
            location="Oujda, Morocco",
            website="outiskteanas.dev",
            linkedin="linkedin.com/in/anass-outiskte",
            github="github.com/anas-ou",
        ),
        summary="orig summary",
        skills=["Java", "Python"],
        experience=[
            ExperienceItem(
                company="Zone01 Oujda",
                title="Full-Stack Developer Trainee",
                dates="Jan 2024 - Present",
                location="Oujda, MAR",
                bullets=["orig bullet"],
            )
        ],
        projects=[
            ProjectItem(
                name="SafeScroll 2025",
                url="https://example.com/safe",
                bullets=["orig p bullet"],
                tools=["Go", "React Native"],
            )
        ],
        education=[
            EducationItem(
                institution="EST Laayoune",
                degree="Diploma in Software Engineering (DUT)",
                dates="Sept 2020 - June 2022",
            )
        ],
        certifications=[
            CertificationItem(
                name="B1 English for Developers",
                issuer="FreeCodeCamp",
                date="Jan 2026",
            )
        ],
    )


def test_enforce_locked_facts_restores_protected_fields() -> None:
    original = _resume()
    locked = extract_locked_facts(original)

    tampered = _resume()
    tampered.name = "CHANGED"
    tampered.contact.email = "hacker@evil.com"
    tampered.experience[0].company = "FAKE CORP"
    tampered.experience[0].dates = "2099"
    tampered.education[0].institution = "FAKE UNIVERSITY"
    tampered.education[0].dates = "2099"
    tampered.projects[0].name = "FAKE"
    tampered.projects[0].url = "https://evil.com"
    tampered.certifications[0].date = "9999"
    tampered.experience[0].bullets = ["rewritten bullet OK"]
    tampered.summary = "new summary OK"

    fixed = enforce_locked_facts(tampered, locked)

    assert fixed.name == "Anass Outiskte"
    assert fixed.contact.email == "outiskteanas@gmail.com"
    assert fixed.experience[0].company == "Zone01 Oujda"
    assert fixed.experience[0].dates == "Jan 2024 - Present"
    assert fixed.education[0].institution == "EST Laayoune"
    assert fixed.education[0].dates == "Sept 2020 - June 2022"
    assert fixed.projects[0].name == "SafeScroll 2025"
    assert fixed.projects[0].url == "https://example.com/safe"
    assert fixed.certifications[0].date == "Jan 2026"
    # Rewritable fields remain as provided
    assert fixed.summary == "new summary OK"
    assert fixed.experience[0].bullets == ["rewritten bullet OK"]
