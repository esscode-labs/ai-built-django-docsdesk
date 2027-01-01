"""The hunt check. The format check always runs. The 'did you find the planted bugs' check runs through
`python -m checks lab-13`, which supplies the sealed hashes: the bug list stays out of the student tree."""

import hashlib
import os
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ("Where", "Repro", "Expected", "Actual", "Severity")


def digest(where):
    """The last dotted part of the name is what counts: OnlineModel.complete and complete are the same place."""
    path, _, name = where.strip().partition("::")
    return hashlib.sha256(f"docsdesk-hunt|{path}::{name.split('.')[-1]}".encode()).hexdigest()


def findings():
    text = (ROOT / "findings.md").read_text()
    blocks = re.split(r"^## ", text, flags=re.M)[1:]
    return [dict(re.findall(r"^- (\w+):\s*(.*)$", b, flags=re.M)) for b in blocks]


def test_every_finding_has_a_where_a_repro_and_an_expected_vs_actual():
    items = findings()
    assert len(items) >= 5, "write at least five findings (one '## F1' block each)"
    for i, item in enumerate(items, 1):
        for field in FIELDS:
            minimum = 3 if field in {"Repro", "Expected", "Actual"} else 1
            assert len(item.get(field, "").split()) >= minimum, f"F{i}: write {field}"
        assert re.fullmatch(r"[\w/.]+\.py::[\w.]+", item["Where"].strip()), f"F{i}: Where looks like path/file.py::name"
        assert item["Severity"].strip().lower() in {"high", "medium", "low"}, f"F{i}: Severity is high, medium or low"


def test_findings_are_distinct():
    wheres = [digest(f.get("Where", "")) for f in findings()]
    assert len(set(wheres)) == len(wheres), "two findings point at the same place"


@pytest.mark.skipif(not os.environ.get("DOCSDESK_SEALED_GROUPS"), reason="run it with: python -m checks lab-13")
def test_at_least_five_of_the_six_planted_bugs_are_found():
    groups = [set(g.split("|")) for g in os.environ["DOCSDESK_SEALED_GROUPS"].split(",")]
    mine = {digest(f["Where"]) for f in findings()}
    hit = sum(1 for g in groups if g & mine)
    assert hit >= 5, f"you matched {hit} of {len(groups)} planted bugs; you need 5. Re-read the threats and the tests."
