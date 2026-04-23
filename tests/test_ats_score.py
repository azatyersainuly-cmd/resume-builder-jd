from app.models import Contact, ExperienceItem, ResumeData
from app.services.ats_score import compute_ats_score


def test_ats_score_matches_case_insensitive() -> None:
    resume = ResumeData(
        name="Anass",
        contact=Contact(),
        summary="AWS RDS and query optimization at scale.",
        skills=["Python", "SQL"],
        experience=[
            ExperienceItem(
                company="Zone01", title="Dev", dates="2024",
                bullets=["Performance tuning and data modeling."],
            )
        ],
    )
    score = compute_ats_score(resume, ["AWS", "Python", "Missing", "Query optimization"])
    assert score.total_keywords == 4
    assert "Python" in score.matched_keywords
    assert "AWS" in score.matched_keywords
    assert "Query optimization" in score.matched_keywords
    assert "Missing" in score.missing_keywords
    assert score.score == 75.0


def test_ats_score_empty_keywords_returns_zero() -> None:
    resume = ResumeData(name="x", contact=Contact())
    score = compute_ats_score(resume, [])
    assert score.score == 0.0
    assert score.total_keywords == 0
