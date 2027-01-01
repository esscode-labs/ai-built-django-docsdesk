# Lab 2: make the cap refuse before the call

Lesson 2. Time: up to 8 minutes. Offline; no key, no network.

Start: `python tools/checkout_lesson.py 2 --start`, then `cd work`.

1. Run `python -m pytest -q tests/test_budget.py`. The call that goes over the cap still reaches the stub model.
2. In `docsdesk/ai/budget.py`, write `RunBudget.check`: raise `BudgetExceeded` when the tokens already used plus the planned tokens go over the cap.
3. Run the tests again, then from the playground root: `python -m checks lab-02`.
4. Also run `python -m checks key-hygiene` to see the key scanner pass.

Files: `docsdesk/ai/budget.py`.
Optional, local-only: make a `.env` from `.env.example`, set a spending cap at your provider first, then try online mode with one question. Never paste the key anywhere else.
