"""The cross-customer suite. Customer A must never see customer B, at every layer: rows, search, answers, the widget
endpoint and the keys. Real rows, real test database, no mocks. Read it as the answer to "what did we prove?"."""

import json

import pytest
from django.apps import apps

from docsdesk.ai.adapter import Completion
from docsdesk.ai.budget import CappedAdapter, RunBudget
from docsdesk.answering import NO_SOURCE_TEXT, answer_question
from docsdesk.models import Answer, Chunk, Conversation, Customer, Document, TenantModel
from docsdesk.ratelimit import allow_request
from docsdesk.retrieval import retrieve

from .conftest import HARBOR_DOC, PINE_DOC
from .test_scoping import TENANT_MODELS


def paragraphs(text):
    return [p.strip() for p in text.split("\n\n") if p.strip()]


def widget_post(client, customer, question, visitor="v1"):
    return client.post(
        f"/api/widget/{customer.public_key}/ask/",
        data=json.dumps({"question": question, "visitor": visitor}),
        content_type="application/json",
    )


def test_01_every_tenant_model_is_in_the_scoping_test_list(db):
    found = {m.__name__ for m in apps.get_models() if issubclass(m, TenantModel) and not m._meta.abstract}
    assert found == TENANT_MODELS, "a new tenant model must be added to TENANT_MODELS in test_scoping.py"


def test_02_for_customer_returns_only_that_customers_rows_for_every_tenant_model(harbor, pine):
    for customer in (harbor, pine):
        conversation = Conversation.objects.create(customer=customer, visitor_token="t")
        Answer.objects.create(customer=customer, conversation=conversation, question="q", text="a")
    for model in (Document, Chunk, Conversation, Answer):
        for mine, other in ((harbor, pine), (pine, harbor)):
            rows = model.objects.for_customer(mine)
            assert rows.exists() and not rows.filter(customer=other).exists(), model.__name__


def test_03_a_chunk_cannot_be_attached_to_another_customers_document_by_save_or_bulk_create(harbor, pine):
    foreign = Document.objects.for_customer(pine).first()
    with pytest.raises(ValueError):
        Chunk(customer=harbor, document=foreign, ordinal=99, text="x").save()
    with pytest.raises(ValueError):
        Chunk.objects.bulk_create([Chunk(customer=harbor, document=foreign, ordinal=98, text="x")])
    assert not Chunk.objects.for_customer(harbor).filter(document=foreign).exists()


def test_04_deleting_one_customer_leaves_the_other_untouched(harbor, pine):
    before = Chunk.objects.for_customer(pine).count()
    harbor.delete()
    assert Chunk.objects.for_customer(pine).count() == before and Document.objects.for_customer(pine).exists()


def test_05_search_with_every_paragraph_of_the_other_customer_finds_none_of_its_chunks(harbor, pine):
    pine_ids = set(Chunk.objects.for_customer(pine).values_list("id", flat=True))
    for question in paragraphs(PINE_DOC) + ["refund", "parking", "cancel"]:
        assert not {h.chunk_id for h in retrieve(harbor, question)} & pine_ids, question
    harbor_ids = set(Chunk.objects.for_customer(harbor).values_list("id", flat=True))
    for question in paragraphs(HARBOR_DOC) + ["refund", "gift"]:
        assert not {h.chunk_id for h in retrieve(pine, question)} & harbor_ids, question


def test_06_the_widget_endpoint_never_returns_the_other_customers_text(client, harbor, pine, settings):
    settings.RATE_PER_CLIENT = settings.RATE_PER_CUSTOMER = 1000
    for question in paragraphs(PINE_DOC):
        body = widget_post(client, harbor, question).json()
        assert "front desk" not in json.dumps(body) and "behind the building" not in json.dumps(body)


def test_07_the_same_visitor_token_gives_two_separate_conversations(client, harbor, pine):
    widget_post(client, harbor, "gift cards", visitor="same")
    widget_post(client, pine, "parking", visitor="same")
    assert (
        Conversation.objects.for_customer(harbor).count() == 1 and Conversation.objects.for_customer(pine).count() == 1
    )
    assert not Answer.objects.for_customer(harbor).filter(question="parking").exists()


def test_08_a_model_that_cites_the_other_customers_chunk_gets_its_answer_replaced(harbor, pine):
    foreign_id = Chunk.objects.for_customer(pine).first().pk

    class Forger:
        def complete(self, prompt, max_tokens):
            return Completion(f"Parking is free. [c:{foreign_id}]", 5, 5)

    answer = answer_question(harbor, "gift cards", CappedAdapter(Forger(), RunBudget(5000)))
    assert answer.flagged and answer.text == NO_SOURCE_TEXT and answer.cited_chunk_ids == []


def test_09_staff_of_one_customer_cannot_upload_into_another(client, harbor, pine, staff_of_harbor):
    client.force_login(staff_of_harbor)
    from django.core.files.uploadedfile import SimpleUploadedFile

    before = Document.objects.for_customer(pine).count()
    response = client.post(
        "/api/documents/",
        {"customer": pine.public_key, "title": "x", "file": SimpleUploadedFile("a.txt", b"hello there")},
    )
    assert response.status_code == 404 and Document.objects.for_customer(pine).count() == before


def test_10_the_public_key_opens_nothing_in_management_and_each_secret_shows_only_its_own_rows(client, harbor, pine):
    harbor_secret, pine_secret = harbor.issue_secret(), pine.issue_secret()
    widget_post(client, harbor, "weather on mars")
    widget_post(client, pine, "pluto")
    assert client.get("/api/questions/", headers={"X-Customer-Key": harbor.public_key}).status_code == 404
    assert client.get("/api/questions/", headers={"X-Secret-Key": "dds_wrong"}).status_code == 404
    mine = client.get("/api/questions/", headers={"X-Secret-Key": harbor_secret}).json()["unanswered"]
    theirs = client.get("/api/questions/", headers={"X-Secret-Key": pine_secret}).json()["unanswered"]
    assert [q["question"] for q in mine] == ["weather on mars"] and [q["question"] for q in theirs] == ["pluto"]


def test_11_a_customer_with_no_secret_is_not_reachable_with_a_blank_header(client, harbor):
    assert harbor.secret_hash == ""
    assert client.get("/api/questions/").status_code == 404
    assert client.get("/api/questions/", headers={"X-Secret-Key": ""}).status_code == 404


def test_12_the_secret_is_shown_once_and_stored_only_as_a_hash(harbor):
    secret = harbor.issue_secret()
    harbor.refresh_from_db()
    assert harbor.secret_hash and harbor.secret_hash != secret and secret not in str(harbor.__dict__)
    assert harbor.issue_secret() != secret  # a new secret replaces the old one


def test_13_one_customers_traffic_does_not_use_up_the_other_customers_limit(harbor, pine, settings):
    settings.RATE_PER_CLIENT, settings.RATE_PER_CUSTOMER = 100, 2
    assert [allow_request(harbor, "1.1.1.1") for _ in range(3)] == [True, True, False]
    assert allow_request(pine, "1.1.1.1")


def test_14_a_customer_object_from_the_request_is_never_replaced_by_one_from_the_body(client, harbor, pine):
    body = {"question": "gift cards", "customer": pine.public_key, "customer_id": pine.pk}
    response = client.post(
        f"/api/widget/{harbor.public_key}/ask/", data=json.dumps(body), content_type="application/json"
    )
    assert response.status_code == 200
    assert Answer.objects.for_customer(harbor).count() == 1 and not Answer.objects.for_customer(pine).exists()
    assert Customer.objects.count() == 2
