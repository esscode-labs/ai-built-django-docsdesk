"""The regression gate. It runs the golden set and fails if a number gets worse than eval/baseline.json."""

import json
from pathlib import Path

import pytest

from docsdesk.quality import evaluate, load_cases, sweep

BASELINE = json.loads((Path(__file__).resolve().parent.parent / "eval" / "baseline.json").read_text())


@pytest.fixture
def customers(harbor, pine):
    return {"harbor": harbor, "pine": pine}


def test_the_golden_file_is_well_formed():
    cases = load_cases()
    assert len({c["id"] for c in cases}) == len(cases) >= 12
    assert {c["expect"] for c in cases} == {"answer", "refuse"}
    assert all(c.get("must_contain") for c in cases if c["expect"] == "answer")
    assert set(BASELINE["known_gaps"]) <= {c["id"] for c in cases}


def test_the_gate_holds_at_the_baseline(customers, settings):
    settings.RETRIEVAL_MIN_COVERAGE = BASELINE["threshold"]
    report = evaluate(customers, load_cases())
    assert report.correct_answers >= BASELINE["min_correct_answers"], report.false_refusals
    assert len(report.false_answers) <= BASELINE["max_false_answers"], report.false_answers
    assert len(report.bad_citations) <= BASELINE["max_bad_citations"], report.bad_citations
    assert set(report.false_answers) <= set(BASELINE["known_gaps"]), "a NEW false answer: fix it or explain it"


def test_the_known_gap_is_real_and_only_a_stricter_threshold_hides_it_at_a_price(customers):
    rows = dict(sweep(customers, load_cases(), [0.5, 0.7, 0.8]))
    assert "harbor-gift-return" in rows[0.5].false_answers
    assert not rows[0.7].false_answers and rows[0.7].false_refusals  # hidden, but real questions are refused too


def test_the_sweep_shows_what_each_threshold_trades(customers):
    rows = dict(sweep(customers, load_cases(), [0.2, 0.3, 0.5, 0.6, 0.8]))
    assert len(rows[0.3].false_answers) > len(rows[0.5].false_answers)  # too loose: it answers what it should not
    assert len(rows[0.6].false_refusals) > len(rows[0.5].false_refusals)  # too strict: it refuses what it could answer
    assert len(rows[0.8].false_refusals) > len(rows[0.6].false_refusals)
