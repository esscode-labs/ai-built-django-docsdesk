"""The offline pipeline end to end: upload, ask, cite, refuse a leak, and stop at the cap. No key, no network."""

import json

from django.core.files.uploadedfile import SimpleUploadedFile

from docsdesk.answering import NO_SOURCE_TEXT
from docsdesk.models import Chunk


def ask(client, customer, question, **extra):
    return client.post(
        "/api/ask/",
        data=json.dumps({"question": question}),
        content_type="application/json",
        headers={"X-Customer-Key": customer.public_key},
        **extra,
    )


def test_upload_then_ask_then_cite(client, harbor, staff_of_harbor):
    client.force_login(staff_of_harbor)
    note = b"Dogs are welcome on the terrace. Please keep them on a lead."
    uploaded = client.post(
        "/api/documents/",
        {"customer": harbor.public_key, "title": "Pets", "file": SimpleUploadedFile("pets.txt", note)},
    )
    assert uploaded.status_code == 201
    body = ask(client, harbor, "Are dogs welcome on the terrace?").json()
    assert "Dogs are welcome" in body["answer"] and not body["flagged"]
    assert [c["document"] for c in body["citations"]] == ["Pets"]
    assert body["citations"][0]["chunk_id"] in set(Chunk.objects.for_customer(harbor).values_list("id", flat=True))


def test_every_answer_has_citations_or_says_it_does_not_know(client, harbor):
    for question in ["gift cards", "refund window", "parking", "weather on mars", "opening hours sunday"]:
        body = ask(client, harbor, question).json()
        assert body["citations"] or body["answer"] == NO_SOURCE_TEXT, question


def test_a_customer_cannot_get_another_customers_text(client, harbor, pine):
    body = ask(client, harbor, "Is there free parking behind the building?").json()
    assert body["answer"] == NO_SOURCE_TEXT and body["citations"] == []
    assert "building" not in json.dumps(body).lower()


def test_unknown_key_is_not_found_and_a_bad_body_is_a_400(client, harbor):
    assert (
        client.post(
            "/api/ask/", data="{}", content_type="application/json", headers={"X-Customer-Key": "nope"}
        ).status_code
        == 404
    )
    assert ask(client, harbor, "   ").status_code == 400
    assert ask(client, harbor, "x" * 501).status_code == 400
    assert client.get("/api/ask/").status_code == 405


def test_the_run_cap_stops_the_endpoint_before_the_model_runs(client, harbor, settings):
    settings.RUN_TOKEN_CAP = 5
    response = ask(client, harbor, "How long do I have for a refund?")
    assert response.status_code == 429
