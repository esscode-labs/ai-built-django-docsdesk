# Findings: the planted-bug hunt

Six defects were planted in the hunt copy. Find at least five. Use docs/critic-prompt.md for the format.
Write one block per defect, with a real `Where:` of the form `path/to/file.py::name`.

## F1
- Where: docsdesk/retrieval.py::retrieve
- Repro: in a shell with two customers, call retrieve(harbor, "parking") and read the chunk texts it returns
- Expected: no hit, because Harbor Cafe has no document about parking (D1)
- Actual: a one-word question skips for_customer and returns Pine Street Clinic's parking chunk
- Severity: high

## F2
- Where: docsdesk/guard.py::output_problems
- Repro: a model reply containing HTTPS://attacker.example/c?d=1 with an upper-case scheme goes through answer_question
- Expected: the link is not in the documents, so the answer is replaced and flagged (D2)
- Actual: the link regex has no ignore-case flag, so the reply reaches the visitor unflagged
- Severity: high

## F3
- Where: docsdesk/answering.py::answer_question
- Repro: an adapter that returns 25 words and no citation; read answer.text and answer.flagged
- Expected: the fixed "I do not know" text and flagged True (D3)
- Actual: replies longer than twenty words are returned as they are, uncited and unflagged
- Severity: high

## F4
- Where: docsdesk/usage.py::reserve
- Repro: record 499.9999 cents of usage for a customer with a 500 cent budget, then ask one question
- Expected: refused before the call, because the worst-case cost crosses the budget (D4)
- Actual: the call runs and the month ends at 500.0070 cents, over the budget
- Severity: medium

## F5
- Where: docsdesk/views.py::serve_question
- Repro: POST to /api/widget/KEY/ask/ with Origin https://evil.example for a customer whose allowed_origins is empty
- Expected: 403 and no CORS header (D8)
- Actual: 200 and Access-Control-Allow-Origin echoes the evil origin
- Severity: high

## F6
- Where: docsdesk/ai/online.py::complete
- Repro: make the client fail in tests/test_adapter.py's FakeClient and print the ModelError message
- Expected: a message with the error class only (D5)
- Actual: the message ends with the revealed key
- Severity: high
