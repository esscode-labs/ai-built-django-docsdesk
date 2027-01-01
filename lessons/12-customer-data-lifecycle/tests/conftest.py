import pytest
from django.contrib.auth import get_user_model
from django.core.cache import cache

from docsdesk.models import Chunk, Customer, Document, Membership

HARBOR_DOC = """Opening hours: We are open Monday to Saturday from 8 am to 6 pm. We are closed on Sunday.

Refunds: A refund is possible within 14 days of the purchase if you keep the receipt.

Gift cards: Gift cards never expire and can be used in the shop or online.

Delivery: Orders above 30 dollars are delivered free of charge within the city."""

PINE_DOC = """Appointments: Book online or call the front desk. Cancel at least 24 hours before to avoid a fee.

Refunds: Fees for missed visits are not refunded.

Parking: Free parking is behind the building for patients."""


def make_document(customer, title, text, source_name="faq.md"):
    """Real rows, no mocks: one document and one chunk per paragraph."""
    doc = Document.objects.create(customer=customer, title=title, source_name=source_name)
    for i, paragraph in enumerate(p for p in text.split("\n\n") if p.strip()):
        Chunk.objects.create(customer=customer, document=doc, ordinal=i, text=paragraph.strip())
    return doc


@pytest.fixture
def harbor(db):
    customer = Customer.objects.create(name="Harbor Cafe", monthly_budget_cents=500)
    make_document(customer, "Harbor Cafe help", HARBOR_DOC)
    return customer


@pytest.fixture
def pine(db):
    customer = Customer.objects.create(name="Pine Street Clinic", monthly_budget_cents=500)
    make_document(customer, "Pine Street help", PINE_DOC)
    return customer


@pytest.fixture
def staff_of_harbor(harbor):
    user = get_user_model().objects.create_user("hana@harbor.example", password="x" * 12)
    Membership.objects.create(user=user, customer=harbor)
    return user


@pytest.fixture(autouse=True)
def _event_log_in_tmp(settings, tmp_path):
    settings.EVENT_LOG_PATH = str(tmp_path / "events.jsonl")  # a test never writes into the project folder


@pytest.fixture(autouse=True)
def _fresh_rate_limits():
    cache.clear()  # the rate limit lives in the cache; every test starts with empty buckets
