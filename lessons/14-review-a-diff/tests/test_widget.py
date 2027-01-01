"""The widget endpoint: origin rules, preflight, rate limit, no secret in the script."""

import json
from pathlib import Path

import pytest

import docsdesk.views as views

GOOD, BAD = "https://harbor.example", "https://evil.example"


@pytest.fixture
def listed(harbor):
    harbor.allowed_origins = [GOOD]
    harbor.save()
    return harbor


def post(client, customer, question="How many days for a refund?", origin=None):
    extra = {"headers": {"Origin": origin}} if origin else {}
    return client.post(
        f"/api/widget/{customer.public_key}/ask/",
        data=json.dumps({"question": question}),
        content_type="application/json",
        **extra,
    )


def test_an_allowed_origin_gets_an_answer_and_exactly_that_origin_back(client, listed):
    response = post(client, listed, origin=GOOD)
    assert response.status_code == 200 and response["Access-Control-Allow-Origin"] == GOOD
    assert response["Vary"] == "Origin" and "Access-Control-Allow-Credentials" not in response
    assert response.json()["citations"]


def test_an_origin_that_is_not_listed_is_refused_without_cors_headers(client, listed):
    response = post(client, listed, origin=BAD)
    assert response.status_code == 403 and "Access-Control-Allow-Origin" not in response


def test_a_customer_with_no_list_refuses_every_browser_origin(client, harbor):
    assert post(client, harbor, origin=GOOD).status_code == 403


def test_a_request_with_no_origin_is_a_server_call_and_is_still_rate_limited(client, harbor, settings):
    settings.RATE_PER_CLIENT = 2
    assert [post(client, harbor).status_code for _ in range(3)] == [200, 200, 429]


def test_the_preflight_is_answered_only_for_a_listed_origin(client, listed):
    url = f"/api/widget/{listed.public_key}/ask/"
    good = client.options(url, headers={"Origin": GOOD, "Access-Control-Request-Method": "POST"})
    assert good.status_code == 204 and good["Access-Control-Allow-Origin"] == GOOD
    assert good["Access-Control-Allow-Methods"] == "POST" and good["Access-Control-Allow-Headers"] == "Content-Type"
    assert client.options(url, headers={"Origin": BAD}).status_code == 403


def test_a_rate_limited_reply_still_carries_the_cors_header_and_retry_after(client, listed, settings):
    settings.RATE_PER_CLIENT = 1
    post(client, listed, origin=GOOD)
    response = post(client, listed, origin=GOOD)
    assert response.status_code == 429 and response["Retry-After"] == "60"
    assert response["Access-Control-Allow-Origin"] == GOOD


def test_an_unknown_public_key_is_not_found(client, db):
    assert client.post("/api/widget/nope/ask/", data="{}", content_type="application/json").status_code == 404


def test_the_script_is_served_and_holds_no_secret(client, harbor):
    response = client.get("/widget.js")
    body = response.content.decode()
    assert response.status_code == 200 and "javascript" in response["Content-Type"]
    assert "data-key" in body or "dataset.key" in body
    for forbidden in ("MODEL_API_KEY", "SECRET_KEY", "secret", "innerHTML", "eval("):
        assert forbidden not in body, forbidden
    assert harbor.public_key not in body  # the key is written by the customer in the embed tag, not by us


def test_the_script_file_is_the_one_the_view_serves():
    assert views.WIDGET_JS.is_file() and Path(views.WIDGET_JS).read_text().startswith("/* DocsDesk chat widget")
