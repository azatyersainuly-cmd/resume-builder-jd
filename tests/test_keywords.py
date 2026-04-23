from app.services.jd_keywords import extract_keywords


def test_extract_keywords_finds_phrases_and_acronyms() -> None:
    jd = """
    Seeking a Database Engineer with experience in AWS RDS and EC2.
    Responsibilities: performance tuning, query optimization, data modeling,
    backup and recovery. Security+ CE or CISSP required.
    """
    kws = extract_keywords(jd)
    lower = {k.lower() for k in kws}
    # Priority phrases
    assert "query optimization" in lower
    assert "performance tuning" in lower
    assert "data modeling" in lower
    # Acronyms preserved
    assert any(k in ("AWS", "aws") for k in kws)
    assert any(k.lower() == "cissp" for k in kws)


def test_extract_keywords_respects_max() -> None:
    jd = " ".join(["keyword" + str(i) for i in range(500)])
    kws = extract_keywords(jd, max_keywords=10)
    assert len(kws) <= 10
