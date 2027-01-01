"""D4, the money half: per-customer and global monthly caps, checked before the call, with usage records."""

import datetime
import json
from decimal import Decimal

import pytest
from django.utils import timezone

from docsdesk.ai.budget import CappedAdapter, RunBudget
from docsdesk.ai.stub import StubModel
from docsdesk.answering import NO_SOURCE_TEXT, answer_question
from docsdesk.models import Customer, UsageRecord
from docsdesk.usage import CapReached, global_spent_this_month, month_start, release, reserve, settle, spent_this_month

Q = "How long do I have for a refund?"


def adapter(stub):
    return CappedAdapter(stub, RunBudget(100000))


def test_a_normal_answer_leaves_one_settled_usage_record_with_real_tokens(harbor):
    answer_question(harbor, Q, adapter(StubModel()))
    record = UsageRecord.objects.for_customer(harbor).get()
    assert record.settled and record.tokens_in > 0 and record.tokens_out > 0
    assert isinstance(record.cost_cents, Decimal) and 0 < record.cost_cents < Decimal("1")
    assert spent_this_month(harbor) == record.cost_cents


def test_a_customer_with_no_budget_cannot_spend_and_the_model_is_never_called(db):
    broke = Customer.objects.create(name="Harbor Cafe")  # monthly_budget_cents defaults to 0
    from tests.conftest import HARBOR_DOC, make_document

    make_document(broke, "help", HARBOR_DOC)
    stub = StubModel()
    with pytest.raises(CapReached) as caught:
        answer_question(broke, Q, adapter(stub))
    assert caught.value.scope == "customer" and stub.calls == 0


def test_the_cap_is_checked_before_the_call_so_the_call_that_would_cross_it_never_runs(harbor):
    UsageRecord.objects.create(customer=harbor, day=timezone.localdate(), cost_cents=Decimal("499.9999"), settled=True)
    stub = StubModel()
    with pytest.raises(CapReached):
        answer_question(harbor, Q, adapter(stub))
    assert stub.calls == 0
    assert UsageRecord.objects.for_customer(harbor).count() == 1  # no reservation was left behind


def test_the_global_cap_stops_everyone_even_when_the_customer_has_budget(harbor, pine, settings):
    settings.GLOBAL_MONTHLY_CAP_CENTS = Decimal("10")
    UsageRecord.objects.create(customer=pine, day=timezone.localdate(), cost_cents=Decimal("9.9999"), settled=True)
    stub = StubModel()
    with pytest.raises(CapReached) as caught:
        answer_question(harbor, Q, adapter(stub))
    assert caught.value.scope == "global" and stub.calls == 0
    assert global_spent_this_month() == Decimal("9.9999")


def test_last_months_spending_does_not_count_this_month(harbor):
    last_month = month_start(timezone.localdate()) - datetime.timedelta(days=1)
    UsageRecord.objects.create(customer=harbor, day=last_month, cost_cents=Decimal("499"), settled=True)
    assert spent_this_month(harbor) == Decimal("0")
    assert answer_question(harbor, Q, adapter(StubModel())).text != NO_SOURCE_TEXT


def test_no_supporting_chunk_costs_nothing_and_writes_no_record(harbor):
    answer_question(harbor, "What is the parking policy?", adapter(StubModel()))
    assert not UsageRecord.objects.for_customer(harbor).exists()


def test_a_failed_call_releases_its_reservation(harbor):
    class Broken:
        def complete(self, prompt, max_tokens):
            raise RuntimeError("down")

    with pytest.raises(RuntimeError):
        answer_question(harbor, Q, CappedAdapter(Broken(), RunBudget(100000)))
    record = UsageRecord.objects.for_customer(harbor).get()
    assert record.settled and record.cost_cents == Decimal("0")


def test_reserve_settle_and_release_move_the_total_as_expected(harbor):
    record = reserve(harbor, Decimal("1.5000"))
    assert not record.settled and spent_this_month(harbor) == Decimal("1.5000")
    settle(record, 10, 5, Decimal("0.0100"))
    assert spent_this_month(harbor) == Decimal("0.0100")
    other = reserve(harbor, Decimal("2"))
    release(other)
    assert spent_this_month(harbor) == Decimal("0.0100")


def test_one_customers_spending_does_not_use_up_anothers_budget(harbor, pine):
    UsageRecord.objects.create(customer=harbor, day=timezone.localdate(), cost_cents=Decimal("499.9999"), settled=True)
    assert spent_this_month(pine) == Decimal("0")
    assert answer_question(pine, "What time are visits? appointments cancel", adapter(StubModel())) is not None


def test_the_endpoint_answers_429_with_the_same_words_for_both_caps(client, harbor, settings):
    UsageRecord.objects.create(customer=harbor, day=timezone.localdate(), cost_cents=Decimal("500"), settled=True)
    response = client.post(
        "/api/ask/",
        data=json.dumps({"question": Q}),
        content_type="application/json",
        headers={"X-Customer-Key": harbor.public_key},
    )
    assert response.status_code == 429 and response.json() == {"error": "This assistant has reached its monthly limit."}
