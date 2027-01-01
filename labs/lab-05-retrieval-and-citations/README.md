# Lab 5: score with BM25

Lesson 5. Time: up to 8 minutes. Offline; no model, no download.

Start: `python tools/checkout_lesson.py 5 --start`, then `cd work`.

1. Run `python -m pytest -q tests/test_retrieval.py`. The scorer only counts matching words.
2. In `docsdesk/retrieval.py`, write `bm25_scores`: for each query term the idf, times the frequency, times the length factor, summed. The formula is in the lesson and in the hint.
3. Run the tests again, then from the playground root: `python -m checks lab-05`.

Files: `docsdesk/retrieval.py`.
Optional: change `RETRIEVAL_MIN_COVERAGE` and see which questions start or stop finding a source.
