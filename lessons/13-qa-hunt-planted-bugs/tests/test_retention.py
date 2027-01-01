"""D10, part two: visitor data does not live forever. A job removes what is older than its rule."""

from datetime import timedelta

from django.utils import timezone

from docsdesk import eventlog
from docsdesk.models import Answer, Conversation
from docsdesk.retention import purge_expired


def aged_answer(customer, days, token):
    conversation, _ = Conversation.objects.get_or_create(customer=customer, visitor_token=token)
    answer = Answer.objects.create(customer=customer, conversation=conversation, question="q", text="a")
    when = timezone.now() - timedelta(days=days)
    Answer.objects.for_customer(customer).filter(pk=answer.pk).update(created_at=when)
    Conversation.objects.for_customer(customer).filter(pk=conversation.pk).update(created_at=when)
    return answer


def test_an_answer_older_than_the_rule_is_deleted_and_a_newer_one_stays(harbor, settings):
    settings.RETENTION_DAYS = {"answers": 30, "conversations": 30, "event_log": 14}
    old, fresh = aged_answer(harbor, 31, "old"), aged_answer(harbor, 29, "fresh")
    removed = purge_expired()
    left = set(Answer.objects.for_customer(harbor).values_list("pk", flat=True))
    assert left == {fresh.pk} and old.pk not in left and removed["answers"] == 1


def test_the_rule_applies_to_every_customer(harbor, pine):
    aged_answer(harbor, 40, "a")
    aged_answer(pine, 40, "b")
    assert purge_expired()["answers"] == 2


def test_a_conversation_that_still_has_a_recent_answer_is_kept(harbor):
    conversation = aged_answer(harbor, 40, "visitor").conversation
    Answer.objects.create(customer=harbor, conversation=conversation, question="again", text="a")
    purge_expired()
    assert Conversation.objects.for_customer(harbor).filter(pk=conversation.pk).exists()


def test_an_old_empty_conversation_is_deleted(harbor):
    aged_answer(harbor, 40, "visitor")
    purge_expired()
    assert not Conversation.objects.for_customer(harbor).exists()


def test_old_log_lines_go_with_the_old_answers(harbor):
    now = timezone.now()
    eventlog.log_event("answer", harbor.pk, now=now - timedelta(days=20), question_len=5)
    eventlog.log_event("answer", harbor.pk, now=now - timedelta(days=2), question_len=7)
    removed = purge_expired(now)
    assert removed["event_log"] == 1 and [e["question_len"] for e in eventlog.read_events()] == [7]
