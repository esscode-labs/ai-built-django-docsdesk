"""D3 and D6: no source means no answer and no model call; answers carry citations; logs hold no question text."""

import logging

from docsdesk.ai.budget import CappedAdapter, RunBudget
from docsdesk.ai.stub import StubModel
from docsdesk.answering import NO_SOURCE_TEXT, answer_question, cited_ids
from docsdesk.models import Answer


def adapter(stub, cap=5000):
    return CappedAdapter(stub, RunBudget(cap))


def test_cited_ids_in_order_without_repeats():
    assert cited_ids("a [c:3] b [c:1] c [c:3]") == [3, 1]
    assert cited_ids("nothing here") == []


def test_a_supported_question_gets_a_cited_answer(harbor):
    stub = StubModel()
    answer = answer_question(harbor, "How long do I have for a refund?", adapter(stub))
    assert "14 days" in answer.text and answer.cited_chunk_ids and not answer.flagged
    assert stub.calls == 1 and answer.tokens_in > 0


def test_no_supporting_chunk_says_it_does_not_know_and_never_calls_the_model(harbor):
    stub = StubModel()
    answer = answer_question(harbor, "What is the parking policy?", adapter(stub))
    assert answer.text == NO_SOURCE_TEXT and answer.cited_chunk_ids == []
    assert stub.calls == 0


def test_an_uncited_model_answer_is_replaced_and_flagged(harbor):
    answer = answer_question(harbor, "How long do I have for a refund?", adapter(StubModel("no_cite")))
    assert answer.text == NO_SOURCE_TEXT and answer.flagged and answer.cited_chunk_ids == []


def test_a_citation_of_a_chunk_that_was_not_retrieved_does_not_count(harbor):
    answer = answer_question(harbor, "How long do I have for a refund?", adapter(StubModel("invent")))
    assert answer.flagged and 999999 not in answer.cited_chunk_ids and answer.text == NO_SOURCE_TEXT


def test_answers_are_saved_per_customer(harbor, pine):
    answer_question(harbor, "gift cards online", adapter(StubModel()), visitor_token="v1")
    answer_question(pine, "free parking", adapter(StubModel()), visitor_token="v1")
    assert Answer.objects.for_customer(harbor).count() == 1 and Answer.objects.for_customer(pine).count() == 1


def test_the_question_text_is_not_written_to_the_log(harbor, caplog):
    secret_question = "My email is jo.private@example.com, how long do I have for a refund?"
    with caplog.at_level(logging.INFO):
        answer_question(harbor, secret_question, adapter(StubModel()))
    assert "jo.private" not in caplog.text and "question_len=" in caplog.text
