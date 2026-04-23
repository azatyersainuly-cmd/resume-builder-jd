"""Extract keywords/skills from a Job Description for ATS keyword-matching.

Strategy: rule-based extraction + optional LLM fallback. Rule-based only is used
to *score* the final resume so scoring remains deterministic and offline.
"""
from __future__ import annotations

import re
from collections import Counter

# Words that are common enough to never count as meaningful JD keywords.
STOP_WORDS: set[str] = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has",
    "have", "in", "is", "it", "its", "of", "on", "or", "that", "the", "this",
    "to", "was", "were", "will", "with", "you", "your", "we", "our", "us",
    "their", "they", "them", "these", "those", "been", "being", "would",
    "should", "could", "do", "does", "did", "but", "if", "then", "else",
    "than", "not", "no", "so", "such", "any", "all", "some", "more", "most",
    "other", "into", "over", "under", "about", "etc", "e.g.", "i.e.",
    "job", "jobs", "position", "role", "responsibilities", "requirements",
    "qualifications", "summary", "description", "preferred", "required",
    "candidate", "candidates", "team", "work", "working", "experience",
    "years", "year", "ability", "strong", "including", "etc.", "also",
    "plus", "well", "new", "high", "low", "good", "great", "best",
    "day", "shift", "full", "time", "part", "location", "remote",
    "company", "companies", "applicant", "opportunity", "equal", "eeo",
    "ideal", "seeking", "looking", "join", "help", "make", "build",
    "develop", "ensure", "provide", "support", "perform", "conduct",
    "skills", "skill", "knowledge", "understanding", "familiar", "familiarity",
    "exposure", "hands-on", "handson", "practice", "practices",
    "minimum", "active", "able", "must", "may",
}

# Common multi-word ATS phrases that are usually worth preserving verbatim.
PRIORITY_PHRASES: list[str] = [
    "data modeling", "high availability", "query optimization",
    "performance tuning", "database administration", "database performance tuning",
    "backup and recovery", "cloud computing", "disaster recovery",
    "amazon web services", "amazon rds", "amazon ec2", "aws rds", "aws ec2",
    "security clearance", "secret clearance", "top secret", "ts/sci",
    "information technology", "systems engineering", "customer engagement",
    "conflict resolution", "problem solving", "data integrity",
    "performance metrics", "entity relationship", "root cause analysis",
    "ci/cd", "infrastructure as code", "version control",
    "full stack", "full-stack", "back end", "back-end", "front end", "front-end",
    "rest api", "rest apis", "graphql api", "graphql apis",
    "unit testing", "integration testing", "end-to-end testing",
    "agile methodologies", "agile methodology", "scrum", "kanban",
    "machine learning", "deep learning", "natural language processing",
    "test driven development", "test-driven development",
    "object oriented", "object-oriented",
    "sql server", "postgresql", "mysql", "sqlite", "nosql", "mongodb",
    "spring boot", "node.js", "react.js", "next.js", "vue.js",
    "microservices", "service-oriented", "event-driven",
]


def _clean_tokenize(text: str) -> list[str]:
    """Lowercase, strip punctuation, return alphanum tokens."""
    text = text.lower()
    # Preserve plus/sharp/dots in tech names like c++, c#, node.js, .net
    text = re.sub(r"[^a-z0-9+#./\-\s]", " ", text)
    tokens = text.split()
    return tokens


def _extract_phrases(text: str) -> list[str]:
    """Find priority multi-word phrases present in the text."""
    lower = text.lower()
    found = []
    for phrase in PRIORITY_PHRASES:
        if phrase in lower:
            found.append(phrase)
    return found


def extract_keywords(jd_text: str, max_keywords: int = 40) -> list[str]:
    """Return a ranked list of keywords/phrases from a JD.

    Priority order:
      1. Multi-word ATS phrases (PRIORITY_PHRASES).
      2. Capitalized/acronym tokens (likely tech names).
      3. Frequent non-stopword tokens.

    The list is deduplicated and truncated to ``max_keywords``.
    """
    phrases = _extract_phrases(jd_text)

    # Acronyms and capitalized tech terms from the raw text (before lowercasing)
    acronyms: list[str] = []
    for match in re.findall(r"\b[A-Z][A-Za-z0-9+#./\-]{1,}\b", jd_text):
        token = match.strip(".,;:")
        if len(token) >= 2 and token.lower() not in STOP_WORDS:
            acronyms.append(token)

    tokens = _clean_tokenize(jd_text)
    counts = Counter(t for t in tokens if len(t) > 1 and t not in STOP_WORDS)
    common = [w for w, _ in counts.most_common(60)]

    # Merge preserving order, dedup case-insensitively
    ordered: list[str] = []
    seen: set[str] = set()
    for item in phrases + acronyms + common:
        key = item.lower()
        if key in seen:
            continue
        seen.add(key)
        # Drop purely numeric tokens ("2024", "130k")
        if re.fullmatch(r"[0-9.+k/-]+", key):
            continue
        ordered.append(item if item == key or item in phrases else item)
        if len(ordered) >= max_keywords:
            break
    return ordered
