"""Keyword retrieval with a BM25-style score. Offline, deterministic, no model and no download.

The whole search runs over the rows of ONE customer: the queryset is scoped before any scoring happens."""

import math
import re
from collections import Counter
from dataclasses import dataclass

from django.conf import settings

from .models import Chunk

STOPWORDS = frozenset(
    (
        "a an and are as at be but by can could do does for from had has have how i if in is it its me my no not of "
        "on or our so than that the their then there these they this to was we were what when where which who why "
        "will with you your"
    ).split()
)
_WORD = re.compile(r"[a-z0-9]+")
K1, B = 1.5, 0.75


def stem(word: str) -> str:
    """A tiny plural rule so "refund" meets "refunds". It is not real stemming."""
    return word[:-1] if len(word) > 3 and word.endswith("s") and not word.endswith("ss") else word


def tokenize(text: str) -> list[str]:
    return [stem(w) for w in _WORD.findall(text.lower()) if w not in STOPWORDS]


@dataclass(frozen=True)
class Hit:
    chunk_id: int
    document_title: str
    text: str
    score: float


def bm25_scores(query_terms: list[str], docs: list[list[str]]) -> list[float]:
    """TODO (lab 5): this counts matching words. Make it BM25: rare words weigh more, long chunks weigh less."""
    wanted = set(query_terms)
    return [float(sum(1 for word in d if word in wanted)) for d in docs]


def retrieve(customer, question: str, k: int | None = None) -> list[Hit]:
    """The top chunks of THIS customer that cover enough of the question, or an empty list when nothing supports it."""
    terms = sorted(set(tokenize(question)))
    if not terms:
        return []
    chunks = list(
        Chunk.objects.for_customer(customer).select_related("document").filter(document__status="ready").order_by("id")
    )
    tokenized = [tokenize(c.text) for c in chunks]
    scores = bm25_scores(terms, tokenized)
    hits = []
    for chunk, words, score in zip(chunks, tokenized, scores, strict=True):
        coverage = len(set(terms) & set(words)) / len(terms)
        if score > 0 and coverage >= settings.RETRIEVAL_MIN_COVERAGE:
            hits.append(Hit(chunk.id, chunk.document.title, chunk.text, round(score, 4)))
    hits.sort(key=lambda h: (-h.score, h.chunk_id))
    return hits[: k or settings.RETRIEVAL_TOP_K]
