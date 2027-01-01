"""Per-customer and global spending caps with usage records. The cap is checked BEFORE the model call, on a
reservation of the worst-case cost; the call then settles the reservation with the real tokens."""

from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from .models import Customer, UsageRecord


class CapReached(Exception):
    """A monthly cap would be exceeded. `scope` (customer or global) is for the log only."""

    def __init__(self, scope: str):
        super().__init__(f"{scope} monthly cap reached")
        self.scope = scope


def month_start(day):
    return day.replace(day=1)


def spent_this_month(customer, today=None) -> Decimal:
    today = today or timezone.localdate()
    rows = UsageRecord.objects.for_customer(customer).filter(day__gte=month_start(today))
    return sum((r.cost_cents for r in rows), Decimal("0"))


def global_spent_this_month(today=None) -> Decimal:
    """The sum of every customer's scoped total: there is no unscoped read of customer rows anywhere."""
    return sum((spent_this_month(c, today) for c in Customer.objects.all()), Decimal("0"))


@transaction.atomic
def reserve(customer, planned_cost: Decimal, today=None) -> UsageRecord:
    """Refuse (CapReached) or write a reservation of the worst-case cost. Serialized per customer on PostgreSQL."""
    today = today or timezone.localdate()
    locked = Customer.objects.select_for_update().get(pk=customer.pk)  # a no-op on SQLite; a row lock on PostgreSQL
    if spent_this_month(locked, today) + planned_cost > Decimal(locked.monthly_budget_cents):
        raise CapReached("customer")
    if global_spent_this_month(today) + planned_cost > settings.GLOBAL_MONTHLY_CAP_CENTS:
        raise CapReached("global")
    return UsageRecord.objects.create(customer=locked, day=today, cost_cents=planned_cost)


def settle(record: UsageRecord, tokens_in: int, tokens_out: int, cost: Decimal) -> None:
    record.tokens_in, record.tokens_out, record.cost_cents, record.settled = tokens_in, tokens_out, cost, True
    record.save(update_fields=["tokens_in", "tokens_out", "cost_cents", "settled"])


def release(record: UsageRecord) -> None:
    """The call failed before it cost anything we know of: give the reservation back, keep the row as a record."""
    record.cost_cents, record.settled = Decimal("0"), True
    record.save(update_fields=["cost_cents", "settled"])
