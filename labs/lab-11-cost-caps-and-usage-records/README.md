# Lab 11: money without floats

Lesson 11. Time: up to 8 minutes. Offline; no key, no network.

Start: `python tools/checkout_lesson.py 11 --start`, then `cd work`.

1. Run `python -m pytest -q tests/test_costs.py`. The cost is a float, it is not rounded up, and the code uses `float`.
2. In `docsdesk/costs.py`, compute the cost with `Decimal` only: tokens times the rate, divided by `Decimal(1000)`, then `quantize(Decimal("0.0001"), rounding=ROUND_UP)`.
3. Run `tests/test_caps.py` too, then from the playground root: `python -m checks lab-11`.

Files: `docsdesk/costs.py`.
Optional, local-only: ask your agent to find any other place in the project where money or tokens pass through a float.
