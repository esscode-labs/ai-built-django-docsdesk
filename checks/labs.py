"""One entry per lab: the lesson snapshot folder, the test files that decide, and the hint shown on FAIL.

A lab check runs pytest on those files inside the project folder (work/ for you, lessons/NN-... for the solutions)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Lab:
    number: int
    snapshot: str
    tests: tuple[str, ...]
    hint: str


LABS = {
    "lab-01": Lab(
        1,
        "01-preflight-risk-list",
        ("tests/test_threats.py",),
        "Open THREATS.md, fix the first line named above, run the check again. Each threat needs Defence, Test idea, Lecture (like 3.5) and Status; add your own D9.",
    ),
    "lab-02": Lab(
        2,
        "02-offline-mode-and-your-own-key",
        ("tests/test_budget.py", "tests/test_key_hygiene.py"),
        "Open docsdesk/ai/budget.py, RunBudget.check: raise BudgetExceeded when tokens already used plus the planned tokens go over the cap. It runs BEFORE the model call.",
    ),
    "lab-03": Lab(
        3,
        "03-data-model-and-tenant-isolation",
        ("tests/test_models.py", "tests/test_scoping.py"),
        "Open docsdesk/models.py, TenantQuerySet.for_customer: return self.filter(customer=customer), so every read starts from one customer's rows.",
    ),
    "lab-04": Lab(
        4,
        "04-upload-and-chunk-documents",
        ("tests/test_ingest.py",),
        "Open docsdesk/ingest.py, validate_upload: check the suffix, the size, a NUL byte, UTF-8 and empty text, in that order, and raise UploadRejected.",
    ),
    "lab-05": Lab(
        5,
        "05-retrieval-and-citations",
        ("tests/test_retrieval.py",),
        "Open docsdesk/retrieval.py, bm25_scores: idf = log(1 + (n - df + 0.5) / (df + 0.5)), then idf * tf * (K1 + 1) / (tf + K1 * (1 - B + B * length / avg_len)) for each query term.",
    ),
    "lab-06": Lab(
        6,
        "06-answer-endpoint-and-stub-model",
        ("tests/test_answer.py", "tests/test_pipeline.py"),
        "Open docsdesk/answering.py, answer_question: call the model only when hits is not empty (replace the line that says if True). With no hits the answer is NO_SOURCE_TEXT.",
    ),
    "lab-07": Lab(
        7,
        "07-embeddable-chat-widget",
        ("tests/test_origin.py",),
        "Open docsdesk/origin.py, origin_allowed: return True only when the normalized origin is not empty and is in the customer's normalized allowed_origins. An empty list allows nothing.",
    ),
    "lab-08": Lab(
        8,
        "08-prompt-injection-attack-and-defend",
        ("tests/test_output_checks.py",),
        "Open docsdesk/guard.py, output_problems: add rules-leaked (RULE_WINDOW consecutive words of the rules inside the text), link-not-from-documents (a URL not in the retrieved texts) and markdown-image (the text contains '![').",
    ),
    "lab-09": Lab(
        9,
        "09-isolation-hardening",
        ("tests/test_keys.py",),
        "Open docsdesk/keys.py: hash_secret returns the sha256 hex digest; secret_matches is False for an empty secret or empty stored hash, else hmac.compare_digest of the two hashes.",
    ),
    "lab-10": Lab(
        10,
        "10-answer-quality-checks",
        ("tests/test_quality.py",),
        "Open docsdesk/quality.py, support_ratio: take set(tokenize(CITATION.sub(' ', answer_text))); return 0.0 if it is empty, else the size of its overlap with set(tokenize(chunk_text)) divided by its size.",
    ),
    "lab-11": Lab(
        11,
        "11-cost-caps-and-usage-records",
        ("tests/test_costs.py",),
        "Open docsdesk/costs.py, cost_cents: (tokens_in * IN + tokens_out * OUT) / Decimal(1000) with the Decimal rates from settings, then .quantize(Decimal('0.0001'), rounding=ROUND_UP). No float anywhere.",
    ),
    "lab-12": Lab(
        12,
        "12-customer-data-lifecycle",
        ("tests/test_privacy.py", "tests/test_retention.py", "tests/test_erase.py", "tests/test_subprocessors.py"),
        "Four seeded flaws, one test file each, in this order: privacy.py EMAIL (it misses capital letters), retention.py purge_expired (the comparison keeps the wrong rows), erase.py delete_customer (delete the log lines too, check count_rows is all zero, raise ErasureIncomplete, write the record only then), subprocessors.py problems (compare the vendors the inventory names with the list, both ways).",
    ),
    "lab-13": Lab(
        13,
        "13-qa-hunt-planted-bugs",
        ("tests/test_hunt.py",),
        "Write at least five findings in findings.md ('## F1' blocks with Where: path/file.py::name, Repro, Expected, Actual, Severity). Five of the six planted bugs must match. Start from THREATS.md and compare each threat with its tests.",
    ),
    "lab-14": Lab(
        14,
        "14-review-a-diff",
        ("tests/test_review.py",),
        "Read the three patches in review/ and write 'A: approve - reason', 'B: ...', 'C: ...' in review/verdicts.md. A green test run does not decide it: read what each changed line allows, and which test or gate the diff itself edits.",
    ),
    "lab-15": Lab(
        15,
        "15-final-checkpoint-evidence",
        ("tests/test_evidence.py", "tests/test_threats.py"),
        "In EVIDENCE.md add entries for D4 to D9 with Test (path::function), Command, Layers and Not proven here, and keep three honest open risks. D9 is not built: 'Test: none, ...' is allowed only while its Status in THREATS.md is open.",
    ),
}
