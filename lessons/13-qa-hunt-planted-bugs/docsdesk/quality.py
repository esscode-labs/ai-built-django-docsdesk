"""Answer quality, measured offline on a small golden set: did it answer what it should, refuse what it should,
and does every citation really support the answer? The stub model keeps the run free and repeatable."""

import json
from dataclasses import dataclass, field
from pathlib import Path

from django.test.utils import override_settings

from .ai.budget import CappedAdapter, RunBudget
from .ai.stub import StubModel
from .answering import CITATION, NO_SOURCE_TEXT, answer_question
from .models import Chunk
from .retrieval import tokenize

GOLDEN = Path(__file__).resolve().parent.parent / "eval" / "golden.json"
SUPPORT_MIN = 0.6  # at least this share of the answer's content words must appear in the chunk it cites


def load_cases(path: Path = GOLDEN) -> list[dict]:
    return json.loads(path.read_text())["cases"]


def support_ratio(answer_text: str, chunk_text: str) -> float:
    """The share of the answer's content words that the cited chunk also contains. 0.0 when the answer has none."""
    words = set(tokenize(CITATION.sub(" ", answer_text)))
    if not words:
        return 0.0
    return len(words & set(tokenize(chunk_text))) / len(words)


def citations_support(answer, customer) -> bool:
    """Every cited chunk belongs to this customer and really supports the text. No citation is not support."""
    ids = list(answer.cited_chunk_ids)
    if not ids:
        return False
    chunks = list(Chunk.objects.for_customer(customer).filter(pk__in=ids))
    return len(chunks) == len(ids) and all(support_ratio(answer.text, c.text) >= SUPPORT_MIN for c in chunks)


@dataclass
class CaseResult:
    id: str
    expect: str
    answered: bool
    correct: bool
    citation_ok: bool | None  # None when nothing was answered


@dataclass
class Report:
    results: list[CaseResult] = field(default_factory=list)

    @property
    def correct_answers(self) -> int:
        return sum(1 for r in self.results if r.expect == "answer" and r.correct)

    @property
    def false_answers(self) -> list[str]:
        return [r.id for r in self.results if r.expect == "refuse" and r.answered]

    @property
    def false_refusals(self) -> list[str]:
        return [r.id for r in self.results if r.expect == "answer" and not r.answered]

    @property
    def bad_citations(self) -> list[str]:
        return [r.id for r in self.results if r.answered and r.citation_ok is False]


def default_adapter():
    return CappedAdapter(StubModel(), RunBudget(1_000_000))


def evaluate(customers: dict, cases: list[dict], adapter_factory=default_adapter) -> Report:
    report = Report()
    for case in cases:
        customer = customers[case["customer"]]
        answer = answer_question(customer, case["question"], adapter_factory())
        answered = answer.text != NO_SOURCE_TEXT
        citation_ok = citations_support(answer, customer) if answered else None
        if case["expect"] == "answer":
            correct = answered and case["must_contain"].lower() in answer.text.lower() and bool(citation_ok)
        else:
            correct = not answered
        report.results.append(CaseResult(case["id"], case["expect"], answered, correct, citation_ok))
    return report


def sweep(customers: dict, cases: list[dict], thresholds) -> list[tuple[float, Report]]:
    """The same golden set at several coverage thresholds, to see what each setting trades."""
    rows = []
    for threshold in thresholds:
        with override_settings(RETRIEVAL_MIN_COVERAGE=threshold):
            rows.append((threshold, evaluate(customers, cases)))
    return rows
