# AI-Built Django Apps, Section 3: DocsDesk playground (lectures 3.1 to 3.15)

For use with the course. Synthetic data, fictional customers (Harbor Cafe and Pine Street Clinic).

A small support assistant built step by step with a safety harness around it: a threat list first, a model behind one interface with an offline stub as the default, a hard cap checked before every model call, a key that cannot print itself, rows that belong to one customer, a keyword search that never crosses customers, and answers that carry citations or say "I do not know". Every lab runs **offline**: no key, no network, SQLite for tests. Lessons 1 to 6 build the pipeline up to a working retrieval and answer path; lessons 7 to 11 add the embeddable widget (origin allow-list, rate limits), defence against documents that give orders, an isolation test suite with public and secret keys, answer-quality checks with a regression gate, and per-customer and global cost caps; lesson 12 is customer data (a data inventory, redaction before the model, a retention job, a delete path with proof, a subprocessor list); lessons 13 to 15 are the planted-bug hunt, a diff review and the final evidence file.

## Start in 3 steps

**GitHub Codespaces or a dev container**
1. Click "Use this template", then "Open in a codespace" (or "Reopen in Container" in VS Code).
2. Wait for the container to build; it installs the pinned packages by itself.
3. Run `python -m checks all --solutions`. You should see fifteen PASS lines.

**Local (Python 3.12 or newer)**
1. Clone the repository and open the folder.
2. `python -m venv .venv`, activate it, `pip install -r requirements.txt`.
3. `python -m checks all --solutions`.

## How it works

- `lessons/NN-slug/`: the whole project as it is after lesson NN. Small. Each has its own `pytest -q` that passes. Lesson 1 is the risk list only; Django starts in lesson 2.
- `labs/lab-NN-slug/`: the lab instructions and `starter/` files. A starter is the lesson snapshot with one piece taken out or broken.
- `work/`: your copy. `python tools/checkout_lesson.py 4 --start` puts the start of lab 4 there. `python tools/checkout_lesson.py 4` puts the finished lesson 4 there, to catch up.
- `python -m checks lab-04` checks `work/`. It prints PASS, or FAIL with the first problem and a hint. `python -m checks all` checks every lab that is present in `work/`. Add `--solutions` to check the reference solutions.
- `python -m checks quality-gate` runs the golden-set regression gate on the finished project; `python tools/sweep.py` (inside lesson 10 or later) prints the threshold sweep.
- `python -m checks key-hygiene` fails if a key-shaped string appears anywhere in this playground.
- `hooks/pre-commit` (inside each snapshot from lesson 2): copy it to `.git/hooks/` in your own project; it refuses a commit that stages a key-shaped string or a `.env` file.
- `tests/`: `pytest -q` tests the playground itself (starters fail with a hint, solutions pass, no key-shaped strings, the planted traps stay hidden).

When this playground is published as its own template repository, each `lessons/NN-slug/` snapshot becomes a git tag `lesson-NN`, and `git checkout lesson-NN` replaces the checkout script.

## Labs

| Lab | Lecture | Folder | You do | Check |
|---|---|---|---|---|
| 01 | 3.1 | `labs/lab-01-preflight-risk-list/` | finish THREATS.md, add your own D9 | `python -m checks lab-01` |
| 02 | 3.2 | `labs/lab-02-offline-mode-and-your-own-key/` | make the cap refuse before the call | `python -m checks lab-02` |
| 03 | 3.3 | `labs/lab-03-data-model-and-tenant-isolation/` | scope every read to one customer | `python -m checks lab-03` |
| 04 | 3.4 | `labs/lab-04-upload-and-chunk-documents/` | refuse the bad upload | `python -m checks lab-04` |
| 05 | 3.5 | `labs/lab-05-retrieval-and-citations/` | score with BM25 | `python -m checks lab-05` |
| 06 | 3.6 | `labs/lab-06-answer-endpoint-and-stub-model/` | no source, no model call | `python -m checks lab-06` |
| 07 | 3.7 | `labs/lab-07-embeddable-chat-widget/` | the origin allow-list decides | `python -m checks lab-07` |
| 08 | 3.8 | `labs/lab-08-prompt-injection-attack-and-defend/` | check what the model wrote | `python -m checks lab-08` |
| 09 | 3.9 | `labs/lab-09-isolation-hardening/` | a secret stored as a hash | `python -m checks lab-09` |
| 10 | 3.10 | `labs/lab-10-answer-quality-checks/` | does the citation support the answer | `python -m checks lab-10` |
| 11 | 3.11 | `labs/lab-11-cost-caps-and-usage-records/` | money without floats | `python -m checks lab-11` |
| 12 | 3.12 | `labs/lab-12-customer-data-lifecycle/` | fix four seeded flaws: redaction, retention, delete with proof, subprocessor list | `python -m checks lab-12` |
| 13 | 3.13 | `labs/lab-13-qa-hunt-planted-bugs/` | find five of six planted bugs (`python tools/start_hunt.py`) | `python -m checks lab-13` |
| 14 | 3.14 | `labs/lab-14-review-a-diff/` | approve or reject three diffs | `python -m checks lab-14` |
| 15 | 3.15 | `labs/lab-15-final-checkpoint-evidence/` | finish the evidence file (assignment in `assignment/`) | `python -m checks lab-15` |

## Offline mode and your own key

- The default is `DOCSDESK_MODE=offline`: a deterministic stub model. No key, no network, and no provider package is imported.
- Online mode is optional. You create your own key at your provider, set a monthly spending cap there first and check that it exists, then put the key in a git-ignored `.env` on your own machine (see `.env.example`). Never paste it into chat, a log or a lesson file. The project wraps it in `Secret`, which prints as `Secret(***)`.
- The course states no provider price or limit. The per-run cap in this project counts tokens, estimated offline as one word per token; it is a safety net, not an invoice.
- The optional extra package for online mode is not pinned in `requirements.txt` on purpose: install the provider package named in its documentation, for the version you choose.

## Honest limits

- **The online adapter was not run against a real provider here.** Its shape (client constructor with an API key, a messages call with model, max tokens, system and messages, reply blocks of type text, usage with input and output token counts) was checked against the provider's Python SDK documentation, and the adapter is tested with a fake client shaped like it. Check the docs for your SDK version before relying on it. Provider error classes are not used: every failure becomes one `ModelError` without the key or the prompt.
- **Retrieval is keyword search**, a BM25-style score over one customer's chunks with a tiny plural rule. It cannot match synonyms. Embeddings are an optional later lecture and are not part of any check.
- **The token cap uses a word count**, not a real tokenizer. The monthly money caps use FICTIONAL demo rates (cents per 1000 tokens) in `Decimal`; put your provider's own rates in `.env` from its pricing page. A race between two requests that cross a cap at the same instant is only prevented on PostgreSQL (row lock) and is not tested here.
- **The widget protects browsers, not the budget.** The origin allow-list stops other web pages from using a customer's widget; a script outside a browser can send any `Origin`. The rate limits and the monthly caps protect the budget. The rate limit lives in the local cache of one process; a real deployment needs a shared cache and a trusted proxy setup. The widget is plain JavaScript, checked by tests that read it and by one manual browser page (`examples/embed.html`); no automatic browser test is included.
- **Defence against injected instructions is layered and incomplete.** The upload alarm is a phrase list that polite wording passes; the "obey" stub is a simulation of a gullible model, not a real one. Real models vary, so the project also gives the model no tools and shows answers as plain text.
- **The golden set has sixteen questions.** It is a smoke test and a regression gate, not a measure of quality. It contains one known failure on purpose.
- **Hooks, permissions and tests reduce risk; they are not a sandbox.** Run an agent only on a disposable machine or container and never on real data. Syntax of agent settings and hooks depends on your tool version: check the docs for your version.
- **The planted-bug copies** for the hunt are not in the folder tree: `hunt/hunt-final.pack` (six defects for lab 13) and `hunt/hunt-traps.pack` (five defects of the first half) are zlib and base64 patch sets, a courtesy against casual spoilers, not security. Please do not unpack them before the hunt. `lessons/NN-...` are the clean states.

- **Customer data (lesson 12) is engineering basics, not legal advice.** Redaction is a pattern list: it finds emails, card numbers (with a check digit) and phone-like numbers, and it cannot find names or free text. The retention numbers are examples. Deleting a customer covers this project's tables and its event log, not backups, the model provider's side, or any copy you made by hand. The vendors in `data/subprocessors.json` are fictional and every status in it is an example; the region fields say UNVERIFIED on purpose.

## Troubleshooting

- `No module named checks`: run commands from the playground root (the folder with this README).
- `No module named django`: activate the virtual environment and run `pip install -r requirements.txt`.
- `work/ is not empty`: save what you need, then add `--force` to the checkout command.
- `SKIP lab-NN`: the tests for that lab are not in `work/`; run `python tools/checkout_lesson.py NN --start`.
- A check says `FAIL` with a long line: fix the first problem it names and run again.

Licence: For use with the course. Synthetic data, fictional customers.
