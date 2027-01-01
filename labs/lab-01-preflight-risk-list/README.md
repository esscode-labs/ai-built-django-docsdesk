# Lab 1: write the risk list before any code

Lesson 1. Time: up to 8 minutes. Offline; no key, no network.

Start: `python tools/checkout_lesson.py 1 --start`, then `cd work`.

1. Open `THREATS.md`. D1 to D8 have a Risk line and `TODO` in Defence, Test idea and Lecture.
2. For each threat write a Defence (what stops it), a Test idea (what proves it) and a Lecture (where we build it, like `3.5`). The course outline is in the lesson.
3. Keep Status as `open`. Add one threat of your own as D9 with all five fields. Think of a way the bot could look more certain than it is.
4. Run the check from the playground root: `python -m checks lab-01`.

Files: `THREATS.md` (and `tests/test_threats.py`, the check that reads it).
Optional, local-only: ask your agent in plan mode to review your list and name one missing threat. Never give it real data or a key.
