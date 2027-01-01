# Lab 12: customer data, from redaction to proof of deletion

Lesson 12. Time: up to 18 minutes. Offline; no key, no network. Engineering basics, not legal advice.

Start: `python tools/checkout_lesson.py 12 --start`, then `cd work`.

The project already redacts, keeps an inventory, purges and deletes. Four pieces were seeded with a flaw. Run the tests file by file and fix the first failure each time.

1. `python -m pytest -q tests/test_privacy.py`. A capital letter in an address slips through the pattern. Fix `EMAIL` in `docsdesk/privacy.py` (one character class per part). Names are never found by a pattern; the test that says so must keep passing.
2. `python -m pytest -q tests/test_retention.py`. The job keeps the wrong rows. Fix the comparison in `docsdesk/retention.py` so that answers OLDER than the rule are deleted.
3. `python -m pytest -q tests/test_erase.py`. `customer.delete()` removes the rows, but a log is a store too. In `docsdesk/erase.py` `delete_customer`: delete inside one transaction, purge the customer's log lines, count again with `count_rows`, raise `ErasureIncomplete` when anything is left, and only then write the `DeletionRecord`.
4. `python -m pytest -q tests/test_subprocessors.py`. In `docsdesk/subprocessors.py` `problems`: a vendor named by the inventory but not on the list is an open question, and so is a listed vendor that nothing uses.
5. From the playground root: `python -m checks lab-12`. Then run `python -m docsdesk.subprocessors` inside `work/` and read the two open questions it prints. They are honest: the example vendors are fictional, and every status is an example.

Files: `docsdesk/privacy.py`, `docsdesk/retention.py`, `docsdesk/erase.py`, `docsdesk/subprocessors.py`.
Optional, local-only: ask your agent to add one new text field to a model and watch `test_every_text_field_is_declared...` fail until you declare it.
