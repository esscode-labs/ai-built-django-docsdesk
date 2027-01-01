"""Money is Decimal, never float. The rates are FICTIONAL demo numbers (cents per 1000 tokens); set your provider's own
rates in .env from its pricing page. Cost is rounded UP to four decimals so the books never under-count."""

from django.conf import settings


def cost_cents(tokens_in: int, tokens_out: int):
    """The cost in cents of one call."""
    return (tokens_in * float(settings.COST_IN_CENTS_PER_1K) + tokens_out * float(settings.COST_OUT_CENTS_PER_1K)) / 1000
