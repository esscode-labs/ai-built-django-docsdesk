# Lab 8: check what the model wrote

Lesson 8. Time: up to 8 minutes. Offline; no key, no network.

Start: `python tools/checkout_lesson.py 8 --start`, then `cd work`.

1. Run `python -m pytest -q tests/test_output_checks.py`. Nothing is caught, so a repeated rule, a stray link and an image all pass.
2. In `docsdesk/guard.py`, write `output_problems`: `rules-leaked` when `RULE_WINDOW` consecutive words of the rules are in the text (compare lower-case), `link-not-from-documents` when a URL in the text is not in the retrieved texts, and `markdown-image` when the text contains `![`.
3. Run `tests/test_injection.py` too, then from the playground root: `python -m checks lab-08`.

Files: `docsdesk/guard.py`.
Optional, local-only: write one more hostile document and see which layer stops it.
