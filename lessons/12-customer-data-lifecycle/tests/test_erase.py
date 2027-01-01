"""D10, part three: delete a customer everywhere, including the log, and keep proof that holds no personal data."""

import json

import pytest

from docsdesk import eventlog
from docsdesk.ai.stub import StubModel
from docsdesk.answering import answer_question
from docsdesk.erase import ErasureIncomplete, count_rows, customer_ref, delete_customer
from docsdesk.models import Answer, Chunk, Customer, DeletionRecord, Document, Membership


def ask(customer, question="How long do I have for a refund?"):
    return answer_question(customer, question, StubModel(), visitor_token="visitor-1")


def test_deleting_a_customer_leaves_no_row_and_no_log_line(harbor, pine, staff_of_harbor):
    ask(harbor)
    ask(harbor, "gift cards online")
    assert eventlog.count_for_customer(harbor.pk) == 2 and Membership.objects.filter(customer=harbor).exists()
    pk = harbor.pk
    delete_customer(harbor)
    assert not any(count_rows(pk).values())
    assert not Customer.objects.filter(pk=pk).exists() and eventlog.count_for_customer(pk) == 0


def test_the_other_customer_keeps_everything(harbor, pine):
    ask(pine, "free parking")
    before = count_rows(pine.pk)
    delete_customer(harbor)
    assert count_rows(pine.pk) == before and Chunk.objects.for_customer(pine).exists()
    assert eventlog.count_for_customer(pine.pk) == 1


def test_the_proof_has_counts_and_a_hash_and_no_personal_data(harbor):
    ask(harbor)
    record = delete_customer(harbor)
    assert record.customer_ref == customer_ref(harbor.public_key) and len(record.customer_ref) == 16
    assert record.deleted["chunks"] == 4 and record.deleted["answers"] == 1 and record.deleted["event_log"] == 1
    assert not any(record.remaining.values())
    stored = json.dumps([record.customer_ref, record.deleted, record.remaining])
    for private in ("Harbor", harbor.public_key, "visitor-1", "refund"):
        assert private not in stored
    assert DeletionRecord.objects.count() == 1


def test_a_log_line_that_survives_is_reported_not_hidden(harbor, monkeypatch):
    ask(harbor)
    monkeypatch.setattr(eventlog, "purge_customer", lambda pk: 0)  # a delete path that forgot the log
    with pytest.raises(ErasureIncomplete) as caught:
        delete_customer(harbor)
    assert caught.value.remaining == {"event_log": 1}
    assert DeletionRecord.objects.count() == 0, "no proof may be written for an incomplete delete"


def test_documents_and_answers_are_gone_by_table(harbor):
    ask(harbor)
    pk = harbor.pk
    delete_customer(harbor)
    assert not Document.objects.for_customer(pk).exists() and not Answer.objects.for_customer(pk).exists()
