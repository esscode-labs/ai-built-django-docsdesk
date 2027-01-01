# Lab 6: no source, no model call

Lesson 6. Time: up to 8 minutes. Offline; no key, no network.

Start: `python tools/checkout_lesson.py 6 --start`, then `cd work`.

1. Run `python -m pytest -q tests/test_answer.py`. A question with no supporting chunk still reaches the model.
2. In `docsdesk/answering.py`, call the model only when `hits` is not empty (the line that says `if True`).
3. Run the tests, including `tests/test_pipeline.py`, then from the playground root: `python -m checks lab-06`.

Files: `docsdesk/answering.py`.
Optional, local-only: ask your agent to attack the endpoint with five questions that have no source and show the output.
