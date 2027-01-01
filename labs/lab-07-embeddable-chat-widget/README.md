# Lab 7: the allow-list decides

Lesson 7. Time: up to 8 minutes. Offline; no key, no network.

Start: `python tools/checkout_lesson.py 7 --start`, then `cd work`.

1. Run `python -m pytest -q tests/test_origin.py`. Every origin is allowed, even an evil one.
2. In `docsdesk/origin.py`, make `origin_allowed` true only when the normalized origin is on `customer.allowed_origins` (also normalized). An empty origin or an empty list allows nothing.
3. Run `python -m pytest -q tests/test_widget.py` too, then from the playground root: `python -m checks lab-07`.

Files: `docsdesk/origin.py`.
Manual, optional: serve `examples/embed.html` from an origin on the list and open it in a browser. This browser check is not part of the automatic check.
