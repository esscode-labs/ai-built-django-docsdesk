"""Retention: how long visitor data lives. The numbers live in settings.RETENTION_DAYS, the job lives here.

Run it from a scheduler (a daily job). Every read starts from one customer, like everywhere else in the project."""

from datetime import datetime, timedelta

from django.conf import settings
from django.utils import timezone

from . import eventlog
from .models import Answer, Conversation, Customer


def cutoff(now: datetime, days: int) -> datetime:
    return now - timedelta(days=days)


def purge_expired(now: datetime | None = None) -> dict[str, int]:
    """Delete answers, empty conversations and log lines older than their retention. Returns what was removed."""
    now = now or timezone.now()
    days = settings.RETENTION_DAYS
    removed = {"answers": 0, "conversations": 0, "event_log": 0}
    for customer in Customer.objects.all():
        old_answers = Answer.objects.for_customer(customer).filter(created_at__lt=cutoff(now, days["answers"]))
        removed["answers"] += old_answers.count()
        old_answers.delete()
        old_conversations = (
            Conversation.objects.for_customer(customer)
            .filter(created_at__lt=cutoff(now, days["conversations"]))
            .filter(answers__isnull=True)
        )
        removed["conversations"] += old_conversations.count()
        old_conversations.delete()
    removed["event_log"] = eventlog.purge_older_than(days["event_log"], now)
    return removed
