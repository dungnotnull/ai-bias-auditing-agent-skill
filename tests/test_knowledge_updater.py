"""
test_knowledge_updater.py — unit tests for tools/knowledge_updater.py

Tests the pure functions (deduplication, relevance scoring) without making
network calls.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from tools.knowledge_updater import ResearchEntry, compute_relevance, keyword_match_score, recency_score, venue_prestige_score


def test_dedup_key_uses_doi():
    e1 = ResearchEntry(
        title="Fairness", authors="A", year="2024", venue="ArXiv", url="http://x", doi="10.1/a", abstract="abc"
    )
    e2 = ResearchEntry(
        title="Fairness", authors="A", year="2024", venue="ArXiv", url="http://x", doi="10.1/a", abstract="abc"
    )
    assert e1.dedup_key == e2.dedup_key
    print("PASS: dedup_key stable for same DOI")


def test_dedup_key_falls_back_to_url():
    e1 = ResearchEntry(
        title="Fairness", authors="A", year="2024", venue="ArXiv", url="http://x", doi=None, abstract="abc"
    )
    e2 = ResearchEntry(
        title="Fairness", authors="A", year="2024", venue="ArXiv", url="http://y", doi=None, abstract="abc"
    )
    assert e1.dedup_key != e2.dedup_key
    print("PASS: dedup_key falls back to URL hash")


def test_keyword_match_score():
    assert keyword_match_score("algorithmic fairness bias mitigation equalized odds demographic parity predictive parity") > 0.5
    assert keyword_match_score("unrelated gardening article") == 0.0
    print("PASS: keyword_match_score")


def test_venue_prestige_score():
    assert venue_prestige_score("NeurIPS") > venue_prestige_score("Unknown Workshop")
    assert venue_prestige_score("NIST") >= 0.8
    print("PASS: venue_prestige_score")


def test_relevance_score_range():
    entry = ResearchEntry(
        title="Algorithmic fairness and bias mitigation", authors="A", year=str(datetime := __import__('datetime').datetime.utcnow().year),
        venue="NeurIPS", url="http://x", doi=None, abstract="demographic parity equalized odds"
    )
    score = compute_relevance(entry)
    assert 0.0 <= score <= 1.0
    assert score >= 0.7
    print("PASS: relevance_score in [0,1] and high for relevant NeurIPS paper")


if __name__ == "__main__":
    test_dedup_key_uses_doi()
    test_dedup_key_falls_back_to_url()
    test_keyword_match_score()
    test_venue_prestige_score()
    test_relevance_score_range()
    print("All knowledge updater unit tests passed.")

