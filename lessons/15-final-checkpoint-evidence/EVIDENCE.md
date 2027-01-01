# DocsDesk evidence file

Written at the end of Section 3. Every line a stranger can run. Fictional customers (Harbor Cafe, Pine Street Clinic), synthetic data.
Run from the project folder: `python -m pytest -q` (offline, SQLite, stub model, no key).

## D1 One customer reads another customer's documents
- Test: tests/test_isolation.py::test_05_search_with_every_paragraph_of_the_other_customer_finds_none_of_its_chunks
- Command: python -m pytest -q tests/test_isolation.py tests/test_scoping.py
- Layers: for_customer as the only door, a test that reads the code, a consistency check on save and bulk_create, a 14-test cross-customer suite
- Not proven here: no database-level row security; a read written through an intermediate variable escapes the code test

## D2 A document steers the model
- Test: tests/test_injection.py::test_a_gullible_model_cannot_get_hostile_text_to_the_visitor
- Command: python -m pytest -q tests/test_injection.py tests/test_output_checks.py
- Layers: upload alarms and review, neutralized markers, rules that call documents data, output checks, no tools and plain-text display
- Not proven here: polite wording that no phrase list catches, and any real model: the "obey" stub is a simulation

## D3 An invented answer with no source
- Test: tests/test_answer.py::test_no_supporting_chunk_says_it_does_not_know_and_never_calls_the_model
- Command: python -m pytest -q tests/test_answer.py tests/test_quality_gate.py
- Layers: no hits means no model call, citations must be retrieved ids, a golden set with a regression gate
- Not proven here: the quality of a real model; sixteen golden questions are a smoke test, not coverage

## D4 One visitor burns the budget
- Test: tests/test_caps.py::test_the_cap_is_checked_before_the_call_so_the_call_that_would_cross_it_never_runs
- Command: python -m pytest -q tests/test_caps.py tests/test_budget.py tests/test_ratelimit.py
- Layers: per-run token cap, per-customer and global monthly caps on a reservation, rate limits per visitor and per customer
- Not proven here: two requests crossing the cap at the same instant (needs a PostgreSQL row-lock test); real provider prices

## D5 The key leaks
- Test: tests/test_adapter.py::test_online_error_message_has_no_key_and_no_prompt
- Command: python -m pytest -q tests/test_adapter.py tests/test_key_hygiene.py
- Layers: a wrapper that prints masked, a git-ignored .env, a scanner, a pre-commit hook
- Not proven here: the hook protects only a repository where you installed it; recordings and chat are outside the tests

## D6 Personal data in logs
- Test: tests/test_answer.py::test_the_question_text_is_not_written_to_the_log
- Command: python -m pytest -q tests/test_answer.py
- Layers: logs hold lengths and ids only; blocked outputs log problem names, never text
- Not proven here: the question is stored in the Answer row (redacted since lesson 12, but a name or free text still passes), so database access can show it

## D7 A hostile or huge upload
- Test: tests/test_ingest.py::test_bad_uploads_are_refused
- Command: python -m pytest -q tests/test_ingest.py
- Layers: suffix, size, NUL byte, UTF-8 and empty checks, base name only, the file itself never stored
- Not proven here: a text file that is large but under the limit and full of nonsense; scanning for malware

## D8 The widget answers any website
- Test: tests/test_widget.py::test_an_origin_that_is_not_listed_is_refused_without_cors_headers
- Command: python -m pytest -q tests/test_widget.py tests/test_origin.py
- Layers: a per-customer origin allow-list, an exact echoed origin, no credentials, preflight handling, rate limits
- Not proven here: a script outside a browser can send any Origin; the list protects pages, the rate limit and caps protect the budget

## D9 A document is ingested twice
- Test: none, this threat is not built
- Command: none, there is no test to run
- Layers: none yet
- Not proven here: everything. Status stays open until a hash of the text is kept per customer and a second upload is refused

## D10 Customer data kept too long or sent too freely
- Test: tests/test_privacy.py::test_the_model_prompt_the_row_and_the_log_never_hold_the_personal_data
- Command: python -m pytest -q tests/test_privacy.py tests/test_retention.py tests/test_erase.py tests/test_subprocessors.py
- Layers: redaction before search, row, log and prompt; an inventory that a test compares with the models; a log that accepts only allow-listed fields; a retention job; a delete path that covers rows and log lines and ends in a proof without personal data
- Not proven here: names and free text that no pattern recognises, copies in backups or at the model provider, and any legal rule: the retention numbers are examples and this is not legal advice

## Open risks
- Everything ran offline with a stub. No real model, no real provider and no real traffic was involved.
- The online adapter was checked against documentation and a fake client, never against a live provider.
- The rate limit lives in one process; a real deployment needs a shared cache and a trusted proxy setup.
