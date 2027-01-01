"""D1, part one: every row has a customer and the scoped queryset returns only that customer's rows."""

import pytest
from django.db import IntegrityError

from docsdesk.models import Chunk, Customer, Document

from .conftest import make_document


def test_for_customer_returns_only_that_customers_rows(harbor, pine):
    assert Chunk.objects.for_customer(harbor).count() == 4
    assert Chunk.objects.for_customer(pine).count() == 3
    assert not set(Chunk.objects.for_customer(harbor)) & set(Chunk.objects.for_customer(pine))
    assert Document.objects.for_customer(pine).get().title == "Pine Street help"


def test_for_customer_works_on_a_chained_queryset(harbor, pine):
    hits = Chunk.objects.filter(text__icontains="refund").for_customer(pine)
    assert [c.text for c in hits] == ["Refunds: Fees for missed visits are not refunded."]


def test_a_chunk_cannot_belong_to_another_customer_than_its_document(harbor, pine):
    doc = Document.objects.for_customer(harbor).get()
    with pytest.raises(ValueError):
        Chunk.objects.create(customer=pine, document=doc, ordinal=99, text="sneaky")


def test_chunk_positions_are_unique_per_document(harbor):
    doc = Document.objects.for_customer(harbor).get()
    with pytest.raises(IntegrityError):
        Chunk.objects.create(customer=harbor, document=doc, ordinal=0, text="duplicate position")


def test_public_keys_are_unique_and_not_guessable(db):
    a, b = Customer.objects.create(name="A"), Customer.objects.create(name="B")
    assert a.public_key != b.public_key and len(a.public_key) > 20


def test_deleting_a_customer_deletes_only_its_rows(harbor, pine):
    harbor.delete()
    assert Chunk.objects.for_customer(pine).count() == 3
    assert make_document(pine, "again", "One paragraph.") is not None
