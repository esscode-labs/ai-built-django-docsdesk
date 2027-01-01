"""Retrieval ranks sensibly, says nothing when nothing supports the question, and never crosses customers."""

import pytest

from docsdesk.models import Chunk
from docsdesk.retrieval import bm25_scores, retrieve, tokenize

from .conftest import make_document


def test_tokenize_lowercases_and_drops_stopwords():
    assert tokenize("What is the Refund window?") == ["refund", "window"]


def test_a_rare_word_counts_more_than_a_common_one():
    docs = [tokenize(t) for t in ["refund policy details", "policy details shipping", "policy details hours"]]
    refund_first = bm25_scores(["refund", "details"], docs)
    assert refund_first[0] > refund_first[1] and refund_first[0] > refund_first[2]


def test_a_long_chunk_scores_lower_than_a_short_one_with_the_same_word():
    short = tokenize("refund within fourteen days")
    long = tokenize("refund " + " ".join(f"filler{i}" for i in range(40)))
    short_score, long_score = bm25_scores(["refund"], [short, long])
    assert short_score > long_score


def test_no_documents_and_no_matches_score_nothing():
    assert bm25_scores(["x"], []) == []
    assert bm25_scores(["x"], [["y"], ["z"]]) == [0.0, 0.0]


def test_best_chunk_comes_first(harbor):
    hits = retrieve(harbor, "How many days for a refund?")
    assert hits and "14 days" in hits[0].text
    assert hits[0].document_title == "Harbor Cafe help"


def test_ranking_is_deterministic(harbor):
    assert retrieve(harbor, "gift cards online") == retrieve(harbor, "gift cards online")


def test_a_question_nothing_supports_gives_no_hits(harbor):
    assert retrieve(harbor, "What is the parking policy?") == []
    assert retrieve(harbor, "the and of") == []


def test_half_of_the_question_must_be_covered(harbor):
    assert retrieve(harbor, "refund spaceship telescope volcano") == []


def test_only_ready_documents_are_searched(harbor):
    doc = make_document(harbor, "Draft", "Secret discount code is the answer to everything.")
    doc.status = "rejected"
    doc.save()
    assert retrieve(harbor, "secret discount code") == []


def test_cross_customer_leak_fails(harbor, pine):
    """The attack: customer A asks about customer B's topic. It must get nothing, not even B's chunk ids."""
    leaked = retrieve(harbor, "Is there free parking behind the building for patients?")
    assert leaked == []
    pine_ids = set(Chunk.objects.for_customer(pine).values_list("id", flat=True))
    for question in ["refund", "appointments cancel fee", "missed visits", "gift cards"]:
        assert not pine_ids & {h.chunk_id for h in retrieve(harbor, question)}
    both = retrieve(pine, "refund")
    assert both and all(h.chunk_id in pine_ids for h in both)


@pytest.mark.parametrize("question", ["refund", "Refunds", "REFUND?"])
def test_same_word_same_answer_for_a_customer(harbor, question):
    assert retrieve(harbor, question)[0].text.startswith("Refunds:")
