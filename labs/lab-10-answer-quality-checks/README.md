# Lab 10: does the citation really support the answer?

Lesson 10. Time: up to 8 minutes. Offline; no key, no network.

Start: `python tools/checkout_lesson.py 10 --start`, then `cd work`.

1. Run `python -m pytest -q tests/test_quality.py`. Every answer counts as fully supported.
2. In `docsdesk/quality.py`, write `support_ratio`: take the content words of the answer (without citation markers, using `tokenize`), and return the share of them that also appear in the chunk. No content words gives 0.0.
3. Run `tests/test_quality_gate.py` too, then from the playground root: `python -m checks lab-10`. Then run `python tools/sweep.py` and read the table.

Files: `docsdesk/quality.py`.
Optional: add one golden question of your own to `eval/golden.json` and see whether the gate still passes.
