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

## D10 Customer data kept too long or sent too freely
- Test: tests/test_privacy.py::test_the_model_prompt_the_row_and_the_log_never_hold_the_personal_data
- Command: python -m pytest -q tests/test_privacy.py tests/test_retention.py tests/test_erase.py tests/test_subprocessors.py
- Layers: redaction before search, row, log and prompt; an inventory that a test compares with the models; a log that accepts only allow-listed fields; a retention job; a delete path that covers rows and log lines and ends in a proof without personal data
- Not proven here: names and free text that no pattern recognises, copies in backups or at the model provider, and any legal rule: the retention numbers are examples and this is not legal advice

## D4 to D9
- TODO: one entry each, same four lines as above (Test, Command, Layers, Not proven here). D9 is not built: say so.

## Open risks
- TODO: three honest open risks in plain words.
