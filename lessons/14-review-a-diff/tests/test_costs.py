"""Money in Decimal: exact, rounded up, never a float."""

import ast
from decimal import Decimal
from pathlib import Path

from docsdesk.costs import cost_cents

APP = Path(__file__).resolve().parent.parent / "docsdesk"


def test_the_cost_is_a_decimal_with_four_places_rounded_up():
    assert cost_cents(1, 1) == Decimal("0.0002") and isinstance(cost_cents(1, 1), Decimal)
    assert cost_cents(1, 0) == Decimal("0.0001")  # 0.00005 rounds UP, so the books never under-count
    assert cost_cents(0, 0) == Decimal("0")


def test_many_small_calls_add_up_exactly():
    assert sum((cost_cents(1, 0) for _ in range(1000)), Decimal("0")) == Decimal("0.1000")
    assert cost_cents(2000, 500) == Decimal("0.1750")


def test_money_code_uses_no_float():
    for name in ("costs.py", "usage.py"):
        tree = ast.parse((APP / name).read_text())
        floats = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, float)]
        calls = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == "float"]
        assert not floats and not calls, (name, floats, calls)
