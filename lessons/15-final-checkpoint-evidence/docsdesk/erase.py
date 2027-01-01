"""Delete one customer everywhere, then prove it. The proof holds counts and a hash, never personal data.

Engineering basics, not legal advice: the deadlines and exceptions that apply to you depend on where customers live."""

import hashlib

from django.db import transaction

from . import eventlog
from .models import Answer, Chunk, Conversation, Customer, DeletionRecord, Document, Membership, UsageRecord

TENANT_TABLES = {
    "answers": Answer,
    "conversations": Conversation,
    "chunks": Chunk,
    "documents": Document,
    "usage_records": UsageRecord,
}


class ErasureIncomplete(Exception):
    def __init__(self, remaining: dict[str, int]):
        super().__init__(f"data of the customer is still present: {remaining}")
        self.remaining = remaining


def customer_ref(public_key: str) -> str:
    """A short hash of the public key: enough to answer "was this customer deleted?", not enough to name anyone."""
    return hashlib.sha256(public_key.encode()).hexdigest()[:16]


def count_rows(customer_pk: int) -> dict[str, int]:
    counts = {name: model.objects.for_customer(customer_pk).count() for name, model in TENANT_TABLES.items()}
    counts["memberships"] = Membership.objects.filter(customer_id=customer_pk).count()
    counts["customer"] = Customer.objects.filter(pk=customer_pk).count()
    counts["event_log"] = eventlog.count_for_customer(customer_pk)
    return counts


def delete_customer(customer: Customer) -> DeletionRecord:
    """Remove the customer's rows and log lines, check that nothing is left, and keep a record of the counts."""
    pk, ref = customer.pk, customer_ref(customer.public_key)
    before = count_rows(pk)
    with transaction.atomic():
        for model in TENANT_TABLES.values():
            model.objects.for_customer(pk).delete()
        Membership.objects.filter(customer_id=pk).delete()
        customer.delete()
    eventlog.purge_customer(pk)
    remaining = count_rows(pk)
    if any(remaining.values()):
        raise ErasureIncomplete({k: v for k, v in remaining.items() if v})
    return DeletionRecord.objects.create(customer_ref=ref, deleted=before, remaining=remaining)
