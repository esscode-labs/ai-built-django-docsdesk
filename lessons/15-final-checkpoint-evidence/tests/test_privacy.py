"""D10, part one: what is stored, what may reach the model provider, and what the log may hold.
Synthetic people only: fictional names, reserved example domains, phone numbers from the fictional ranges."""

import logging

import pytest

from docsdesk import eventlog
from docsdesk.ai.adapter import Completion
from docsdesk.answering import answer_question
from docsdesk.models import Answer
from docsdesk.privacy import INVENTORY, inventory_by_store, model_bound_stores, redact, undeclared_fields

EMAIL = "ana.ruiz@example.com"
PHONE = "+1 555 010 0142"
CARD = "4242 4242 4242 4242"  # a published payment test number, not a real card


class Recorder:
    """A model that remembers the exact prompt it was given."""

    def __init__(self):
        self.prompts = []

    def complete(self, prompt, max_tokens):
        self.prompts.append(prompt.render())
        first = prompt.context[0][0]
        return Completion(f"A refund is possible within 14 days. [c:{first}]", 10, 10)


@pytest.mark.parametrize(
    ("text", "gone", "placeholder"),
    [
        (f"write to {EMAIL} please", EMAIL, "[email]"),
        ("write to ANA.RUIZ@EXAMPLE.COM please", "ANA.RUIZ", "[email]"),
        (f"call {PHONE} today", "010 0142", "[phone]"),
        ("call (555) 010-0142 today", "010-0142", "[phone]"),
        ("call +44 7700 900123 today", "900123", "[phone]"),
        (f"my card is {CARD}", "4242", "[card]"),
    ],
)
def test_redact_replaces_what_it_knows(text, gone, placeholder):
    result = redact(text)
    assert gone not in result and placeholder in result


def test_redact_leaves_ordinary_numbers_and_words_alone():
    text = "Orders above 30 dollars arrive in 2 days, order 12345678 is open."
    assert redact(text) == text


def test_redact_cannot_find_a_name_and_the_lesson_says_so():
    assert redact("My name is Ana Ruiz") == "My name is Ana Ruiz"


def test_a_long_number_that_is_not_a_card_is_still_hidden_as_a_phone_number():
    assert redact("reference 1234567890123") == "reference [phone]"  # over-hiding is the safe mistake


def test_the_model_prompt_the_row_and_the_log_never_hold_the_personal_data(harbor, caplog):
    recorder = Recorder()
    question = f"How long do I have for a refund? {EMAIL} {PHONE} {CARD}"
    with caplog.at_level(logging.INFO):
        answer = answer_question(harbor, question, recorder, visitor_token="v1")
    assert recorder.prompts, "the question should have reached the model"
    stored = answer.question + Answer.objects.for_customer(harbor).get().question
    log_text = caplog.text + str(eventlog.read_events())
    for secret in (EMAIL, PHONE, CARD, "4242", "010 0142"):
        assert secret not in recorder.prompts[0] and secret not in stored and secret not in log_text
    assert "[email]" in recorder.prompts[0] and "[phone]" in recorder.prompts[0]


def test_the_prompt_carries_no_customer_identity(harbor):
    recorder = Recorder()
    answer_question(harbor, "How long do I have for a refund?", recorder, visitor_token="visitor-token-77")
    prompt = recorder.prompts[0]
    for private in (harbor.name, harbor.public_key, "visitor-token-77", str(harbor.allowed_origins)):
        assert private not in prompt


def test_every_text_field_is_declared_in_the_inventory_or_marked_not_personal(db):
    assert undeclared_fields() == [], "declare the new field in privacy.INVENTORY or in NOT_PERSONAL"


def test_the_inventory_names_who_receives_what():
    stores = inventory_by_store()
    assert len(stores) == len(INVENTORY), "a store is listed twice"
    assert model_bound_stores() == ["Chunk.text", "Answer.question"]
    for item in INVENTORY:
        assert item.why and (item.vendors or item.retention == "ttl"), item.store


def test_the_event_log_refuses_a_field_that_could_hold_text(harbor):
    with pytest.raises(ValueError):
        eventlog.log_event("answer", harbor.pk, question="how do I reset jo@example.com")
    assert eventlog.read_events() == []
