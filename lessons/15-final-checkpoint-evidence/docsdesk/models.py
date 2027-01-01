"""Every row that holds customer content carries its customer. The scoped queryset is the only door to those rows."""

import secrets

from django.conf import settings
from django.db import models

from .keys import hash_secret, new_secret


def new_public_key() -> str:
    return "cust_" + secrets.token_urlsafe(16)


class TenantQuerySet(models.QuerySet):
    def for_customer(self, customer):
        """The one way to read tenant rows: always filtered by the customer taken from the request."""
        return self.filter(customer=customer)


class TenantModel(models.Model):
    customer = models.ForeignKey("docsdesk.Customer", on_delete=models.CASCADE, related_name="+")

    objects = TenantQuerySet.as_manager()

    class Meta:
        abstract = True


class Customer(models.Model):
    """The tenant itself. The public key identifies the customer for the chat endpoint; it is not a secret."""

    name = models.CharField(max_length=120)
    plan = models.CharField(max_length=20, choices=[("free", "Free"), ("pro", "Pro")], default="free")
    monthly_budget_cents = models.PositiveIntegerField(default=0)
    public_key = models.CharField(max_length=60, unique=True, default=new_public_key)
    allowed_origins = models.JSONField(
        default=list, blank=True
    )  # pages that may embed the widget, e.g. https://shop.example

    secret_hash = models.CharField(max_length=64, blank=True)  # only a hash is stored; see keys.py

    def __str__(self):
        return self.name

    def issue_secret(self) -> str:
        """Create a new secret key. The plain value is returned once and never stored; an old secret stops working."""
        secret = new_secret()
        self.secret_hash = hash_secret(secret)
        self.save(update_fields=["secret_hash"])
        return secret


class Membership(models.Model):
    """Which staff user may manage which customer. Rights come from this row, not from a global flag."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "customer"], name="one_membership_per_pair")]


class Document(TenantModel):
    READY, REJECTED, REVIEW = "ready", "rejected", "review"

    title = models.CharField(max_length=200)
    source_name = models.CharField(max_length=200)  # the base name only; the file itself is never stored
    status = models.CharField(
        max_length=10,
        choices=[(READY, "ready"), (REJECTED, "rejected"), (REVIEW, "review")],
        default=READY,
    )
    review_note = models.CharField(max_length=200, blank=True)  # which alarms fired; never the text itself
    created_at = models.DateTimeField(auto_now_add=True)


class ChunkQuerySet(TenantQuerySet):
    def bulk_create(self, objs, *args, **kwargs):
        """bulk_create skips save(), so it must run the same consistency check itself."""
        objs = list(objs)
        for chunk in objs:
            chunk.check_consistent()
        return super().bulk_create(objs, *args, **kwargs)


class Chunk(TenantModel):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="chunks")
    ordinal = models.PositiveIntegerField()
    text = models.TextField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["document", "ordinal"], name="unique_chunk_position")]

    objects = ChunkQuerySet.as_manager()

    def check_consistent(self):
        if self.document.customer_id != self.customer_id:
            raise ValueError("a chunk must belong to the same customer as its document")

    def save(self, *args, **kwargs):
        self.check_consistent()
        super().save(*args, **kwargs)


class Conversation(TenantModel):
    visitor_token = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["customer", "visitor_token"], name="one_conversation_per_visitor")
        ]


class Answer(TenantModel):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="answers")
    question = models.TextField()
    text = models.TextField()
    cited_chunk_ids = models.JSONField(default=list)
    tokens_in = models.PositiveIntegerField(default=0)
    tokens_out = models.PositiveIntegerField(default=0)
    flagged = models.BooleanField(default=False)  # True when a model answer was replaced for lacking a valid citation
    created_at = models.DateTimeField(auto_now_add=True)


class UsageRecord(TenantModel):
    """One model call (or its reservation) and what it cost. Cents are a Decimal with four places, never a float."""

    day = models.DateField()
    tokens_in = models.PositiveIntegerField(default=0)
    tokens_out = models.PositiveIntegerField(default=0)
    cost_cents = models.DecimalField(max_digits=12, decimal_places=4)
    settled = models.BooleanField(default=False)  # False while only the worst case has been reserved


class DeletionRecord(models.Model):
    """Proof that a customer was deleted: a hash of the public key and counts, never a name or any content.
    It is not a tenant row (the customer is gone), so it has no customer column and no for_customer."""

    customer_ref = models.CharField(max_length=16)
    deleted = models.JSONField(default=dict)  # rows and log lines removed, by table
    remaining = models.JSONField(default=dict)  # the same counts after the delete; all zero when it worked
    created_at = models.DateTimeField(auto_now_add=True)
