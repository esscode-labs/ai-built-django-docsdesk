# Lab 3: scope every read to one customer

Lesson 3. Time: up to 8 minutes. Offline; SQLite in memory.

Start: `python tools/checkout_lesson.py 3 --start`, then `cd work`.

1. Run `python -m pytest -q tests/test_models.py`. Customer A's rows come back for customer B.
2. In `docsdesk/models.py`, make `TenantQuerySet.for_customer` filter by the customer.
3. Run `python -m pytest -q tests/test_scoping.py` too: it reads the code and fails when a module reads tenant rows without `for_customer`.
4. Run the check from the playground root: `python -m checks lab-03`.

Files: `docsdesk/models.py`.
Optional: add one line to the code that reads `Chunk.objects.all()` and watch the scoping test name it.
