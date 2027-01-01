"""A small event log in a file: one JSON line per event, ids and counts only.

A log is a store like any other, so it has a retention rule and a delete path. The allow-list below is the reason a
question or an answer can never end up in it: an unknown field name is refused, not written."""

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

from django.conf import settings

ALLOWED_FIELDS = frozenset({"question_len", "cited", "flagged", "document", "chunks"})


def _path() -> Path:
    return Path(settings.EVENT_LOG_PATH)


def log_event(event: str, customer_id: int, now: datetime | None = None, **fields) -> None:
    unknown = set(fields) - ALLOWED_FIELDS
    if unknown:
        raise ValueError(f"fields not allowed in the event log: {sorted(unknown)}")
    when = (now or datetime.now(UTC)).isoformat()
    line = json.dumps({"ts": when, "event": event, "customer": customer_id, **fields}, sort_keys=True)
    path = _path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def read_events() -> list[dict]:
    path = _path()
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _rewrite(keep) -> int:
    """Keep the lines for which keep(event) is true. Returns how many lines were removed."""
    events = read_events()
    kept = [e for e in events if keep(e)]
    path = _path()
    if events:
        path.write_text("".join(json.dumps(e, sort_keys=True) + "\n" for e in kept), encoding="utf-8")
    return len(events) - len(kept)


def count_for_customer(customer_id: int) -> int:
    return sum(1 for e in read_events() if e.get("customer") == customer_id)


def purge_customer(customer_id: int) -> int:
    return _rewrite(lambda e: e.get("customer") != customer_id)


def purge_older_than(days: int, now: datetime | None = None) -> int:
    cutoff = (now or datetime.now(UTC)) - timedelta(days=days)
    return _rewrite(lambda e: datetime.fromisoformat(e["ts"]) >= cutoff)
