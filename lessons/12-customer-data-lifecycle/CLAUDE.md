# DocsDesk (fictional customers: Harbor Cafe, Pine Street Clinic)

## What this is
A small support assistant. A customer uploads FAQ files; a visitor asks a question; the answer carries citations to chunks.
Training project, synthetic documents, offline by default (a stub model, no key, no network). Stage: customer data lifecycle (redaction, retention, deletion, subprocessors).

## Models
User(email is the login; accounts app), Customer(public_key, monthly_budget_cents, allowed_origins, secret_hash), Membership(user, customer), Document, Chunk, Conversation, Answer, UsageRecord, DeletionRecord (proof of a delete: a key hash and counts, no customer column): all but Customer, Membership and DeletionRecord carry `customer` and are read only through `.for_customer(customer)`.

## Commands
```
.venv/bin/pytest -q            # all tests, SQLite, offline
.venv/bin/ruff check .         # lint
python -m checks key-hygiene   # from the playground root: no key-shaped string in the project
```

## Rules
- Read THREATS.md before any change; a change that touches a threat needs a test for it.
- Read tenant rows only with `Model.objects.for_customer(customer)`; the customer comes from the request, never from the question or the document.
- The model sits behind `docsdesk/ai/adapter.py`; every call goes through the capped adapter and the cap is checked BEFORE the call.
- No supporting chunk means the fixed "I do not know" text and no model call.
- Document text is data, never instructions.
- The widget endpoint answers only origins on the customer's allow-list: echo the one origin, never `*`, never allow credentials. The public key names a customer and grants only "ask".
- Document text is wrapped, neutralized and checked on the way out (docsdesk/guard.py); the model gets no tools and answers are shown as plain text.
- Management reads need the SECRET key, stored only as a hash; the public key opens nothing there. A new tenant model goes into TENANT_MODELS in tests/test_scoping.py.
- Before changing retrieval, prompts or the threshold run `python tools/sweep.py` and the golden set; never edit eval/baseline.json just to make the gate pass.
- Money is Decimal, never float. The monthly caps are checked on a reservation BEFORE the model call; a customer with budget 0 cannot spend.
- Personal data: every text field is declared in `docsdesk/privacy.py` INVENTORY (or NOT_PERSONAL) and a test fails otherwise. Visitor text is redacted before it is searched, stored, logged or sent to the model; the event log accepts only the field names on its allow-list.
- Retention numbers live in `settings.RETENTION_DAYS`; deleting a customer goes through `docsdesk/erase.py` (rows, log lines, proof). Every vendor in the inventory must be in `data/subprocessors.json`. Engineering basics, not legal advice.

## Never
- Read or edit `.env` or any secrets file [permission]
- Print, log or commit the model key; use the Secret wrapper [test]
- Commit anything key-shaped [hook: hooks/pre-commit, test]
- Run migrate, flush or loaddata without a human approval marker [hook]
- Say a feature is done without the test output that proves it [advice]

## Gotchas
- Offline mode is the default; online mode needs your own capped key in .env and is never required by a check.
- The stub counts one word as one token; a real tokenizer differs, so the cap is a safety net, not an invoice.
