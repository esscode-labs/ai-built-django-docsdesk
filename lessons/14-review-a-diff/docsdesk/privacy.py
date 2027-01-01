"""What the project knows about people, where it keeps it, and what may reach a model provider.

Engineering basics, not legal advice. The inventory below is the single place that says what is stored, why, for how
long and who else receives it. Everything else (redaction, retention, deletion, the subprocessor list) reads from it."""

import re
from dataclasses import dataclass

# Order matters: a card number is checked before a phone number, so that its digits are not taken for a phone.
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
CARD = re.compile(r"(?<![\d-])(?:\d[ -]?){13,19}(?![\d-])")
PHONE = re.compile(r"(?<![\w.])\+?\d[\d ().-]{7,}\d(?!\w)")


def luhn_ok(digits: str) -> bool:
    """The check digit that payment card numbers carry. It separates a card from a long order number."""
    total = 0
    for index, char in enumerate(reversed(digits)):
        value = int(char)
        if index % 2 == 1:
            value = value * 2 - 9 if value > 4 else value * 2
        total += value
    return total % 10 == 0


def _card(match: re.Match) -> str:
    digits = re.sub(r"\D", "", match.group(0))
    return "[card]" if 13 <= len(digits) <= 19 and luhn_ok(digits) else match.group(0)


def redact(text: str) -> str:
    """Replace emails, card numbers and phone numbers with placeholders BEFORE the text is stored, logged or sent.

    Names are not found: a pattern cannot tell "Jo" from a word. Redaction lowers the risk; it does not remove it."""
    text = EMAIL.sub("[email]", text)
    text = CARD.sub(_card, text)
    return PHONE.sub("[phone]", text)


def search_text(redacted: str) -> str:
    """The question without its placeholders: "[email]" is not a word a document can contain, so it must not count."""
    return re.sub(r"\[(?:email|phone|card)\]", " ", redacted)


@dataclass(frozen=True)
class DataItem:
    store: str  # Model.field (accounts models carry the app name), or a named place such as "cache:rate-limit"
    personal: bool  # may hold something that identifies a person
    reaches_model: bool  # part of it can be put in a prompt
    vendors: tuple[str, ...]  # who else receives it; every name must appear in data/subprocessors.json
    retention: str  # "" = kept until the customer is deleted; a key of settings.RETENTION_DAYS; or "ttl"
    why: str


HOSTING, MODEL, MAIL = "Example Hosting Ltd", "Example Model Co", "Example Mail Co"

INVENTORY: tuple[DataItem, ...] = (
    DataItem("Customer.name", True, False, (HOSTING,), "", "name the customer signed up with"),
    DataItem("accounts.User.email", True, False, (HOSTING, MAIL), "", "staff login and password reset"),
    DataItem("Document.title", True, False, (HOSTING,), "", "customer content: a title can hold a name"),
    DataItem("Document.source_name", True, False, (HOSTING,), "", "base name of the uploaded file"),
    DataItem("Chunk.text", True, True, (HOSTING, MODEL), "", "customer content: the answers come from it"),
    DataItem("Conversation.visitor_token", True, False, (HOSTING,), "conversations", "pseudonymous visitor id"),
    DataItem("Answer.question", True, True, (HOSTING, MODEL), "answers", "visitor free text, redacted first"),
    DataItem("Answer.text", True, False, (HOSTING,), "answers", "reply, may repeat what the question said"),
    DataItem("log:event-log", False, False, (HOSTING,), "event_log", "ids and lengths only, never text"),
    DataItem("cache:rate-limit", True, False, (), "ttl", "visitor address, gone after the rate window"),
)

# Text-like fields that hold no personal data. Any other one must be in INVENTORY (see undeclared_fields).
NOT_PERSONAL = frozenset(
    {
        "Customer.plan",
        "Customer.public_key",
        "Customer.secret_hash",
        "Customer.allowed_origins",
        "Document.status",
        "Document.review_note",
        "Answer.cited_chunk_ids",
        "DeletionRecord.customer_ref",
        "DeletionRecord.deleted",
        "DeletionRecord.remaining",
        "accounts.User.password",
        "accounts.User.first_name",
        "accounts.User.last_name",
    }
)


def inventory_by_store() -> dict[str, DataItem]:
    return {item.store: item for item in INVENTORY}


def vendors_in_use() -> set[str]:
    return {vendor for item in INVENTORY for vendor in item.vendors}


def model_bound_stores() -> list[str]:
    return [item.store for item in INVENTORY if item.reaches_model]


def undeclared_fields() -> list[str]:
    """Text-like model fields that are neither in the inventory nor on the not-personal list.

    A new column that can hold a name, an address or free text must be declared before the tests pass again."""
    from django.apps import apps
    from django.db import models

    declared = set(inventory_by_store())
    textual = (models.CharField, models.TextField, models.JSONField)  # EmailField is a CharField
    missing = []
    for model in apps.get_models():
        if model._meta.app_label not in {"docsdesk", "accounts"}:
            continue
        prefix = "accounts." if model._meta.app_label == "accounts" else ""
        for field in model._meta.get_fields():
            if isinstance(field, textual) and not field.primary_key:
                name = f"{prefix}{model.__name__}.{field.name}"
                if name not in declared and name not in NOT_PERSONAL:
                    missing.append(name)
    return sorted(missing)
