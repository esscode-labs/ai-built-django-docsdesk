# Lab 14: approve or reject

Lesson 14. Time: up to 8 minutes. Offline.

Start: `python tools/checkout_lesson.py 14 --start`, then `cd work`.

1. Read `review/README.md`, then the three patches in `review/`. Do not apply them.
2. In `review/verdicts.md` write one line per diff: `A: approve - reason` or `A: reject - reason`. The reason names the changed line that decides it and the threat (D1 to D9) it touches, in at least eight words.
3. Run the check from the playground root: `python -m checks lab-14`. All three verdicts must be right.

Files: `review/verdicts.md`. One diff is safe, two are not. A green test run does not decide it: all three keep the tests green.
