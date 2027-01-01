"""A fixed-window rate limit on the Django cache: one bucket per visitor, one per customer.

The per-customer bucket is the ceiling that protects the customer's budget when many visitors (or a script that
changes address) arrive together. A local-memory cache lives in one process; production needs a shared cache."""

from django.conf import settings
from django.core.cache import cache


def hit(scope: str, ident: object, limit: int, window: int) -> bool:
    """Count this request in its window. True while the count is within the limit."""
    key = f"rl:{scope}:{ident}"
    cache.add(key, 0, timeout=window)
    try:
        count = cache.incr(key)
    except ValueError:  # the key expired between add and incr
        cache.set(key, 1, timeout=window)
        count = 1
    return count <= limit


def allow_request(customer, client_id: str) -> bool:
    window = settings.RATE_WINDOW_SECONDS
    per_client = hit(f"client:{customer.pk}", client_id or "unknown", settings.RATE_PER_CLIENT, window)
    per_customer = hit("customer", customer.pk, settings.RATE_PER_CUSTOMER, window)
    return per_client and per_customer
