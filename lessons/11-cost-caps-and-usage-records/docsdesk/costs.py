"""Money is Decimal, never float. The rates are FICTIONAL demo numbers (cents per 1000 tokens); set your provider's own
rates in .env from its pricing page. Cost is rounded UP to four decimals so the books never under-count."""

from decimal import ROUND_UP, Decimal

from django.conf import settings

FOUR_PLACES = Decimal("0.0001")


def cost_cents(tokens_in: int, tokens_out: int) -> Decimal:
    """The cost in cents of one call, as an exact Decimal rounded up."""
    raw = (tokens_in * settings.COST_IN_CENTS_PER_1K + tokens_out * settings.COST_OUT_CENTS_PER_1K) / Decimal(1000)
    return raw.quantize(FOUR_PLACES, rounding=ROUND_UP)
