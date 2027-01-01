"""Citation correctness: a citation must point at a chunk that really says what the answer says."""

from docsdesk.ai.adapter import Completion
from docsdesk.ai.budget import CappedAdapter, RunBudget
from docsdesk.answering import answer_question
from docsdesk.models import Chunk
from docsdesk.quality import citations_support, support_ratio


def test_an_answer_that_repeats_the_chunk_is_fully_supported():
    assert support_ratio("Refunds are possible within 14 days. [c:3]", "A refund is possible within 14 days.") == 1.0


def test_an_unrelated_answer_has_no_support_and_an_empty_one_has_none_either():
    assert support_ratio("Parking is free behind the building.", "Gift cards never expire.") == 0.0
    assert support_ratio("[c:3]", "anything at all") == 0.0


def test_half_supported_words_give_a_ratio_between():
    assert 0.3 < support_ratio("refund gift parking delivery", "A refund and a gift card.") < 0.7


def test_a_real_answer_has_supporting_citations(harbor):
    answer = answer_question(harbor, "How long do I have for a refund?", CappedAdapter(_stub(), RunBudget(5000)))
    assert citations_support(answer, harbor)


def test_a_valid_but_wrong_citation_is_caught(harbor):
    gift = Chunk.objects.for_customer(harbor).get(text__startswith="Gift cards")
    refund = Chunk.objects.for_customer(harbor).get(text__startswith="Refunds")

    class Mismatch:
        def complete(self, prompt, max_tokens):  # says the refund sentence but cites the gift card chunk
            return Completion(f"A refund is possible within 14 days. [c:{gift.pk}]", 5, 5)

    answer = answer_question(harbor, "refund", CappedAdapter(Mismatch(), RunBudget(5000)))
    assert answer.cited_chunk_ids in ([gift.pk], [])  # the pipeline accepts any retrieved id; the check is stricter
    if answer.cited_chunk_ids:
        assert not citations_support(answer, harbor)
    assert refund.pk != gift.pk


def _stub():
    from docsdesk.ai.stub import StubModel

    return StubModel()
