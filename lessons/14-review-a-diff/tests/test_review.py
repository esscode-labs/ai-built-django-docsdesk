"""The review lab. The format check always runs; the verdict check needs the sealed hashes (python -m checks lab-14)."""

import hashlib
import os
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def digest(diff_id, verdict):
    return hashlib.sha256(f"docsdesk-review|{diff_id.lower()}|{verdict.lower()}".encode()).hexdigest()


def verdicts():
    text = (ROOT / "review" / "verdicts.md").read_text()
    return {
        m[0].upper(): (m[1].lower(), m[2].strip())
        for m in re.findall(r"^([A-C]):\s*(approve|reject)\s*-\s*(.+)$", text, flags=re.M | re.I)
    }


def test_the_three_diffs_exist_and_have_content():
    for name in ("a", "b", "c"):
        assert "+++ b/" in (ROOT / "review" / f"diff-{name}.patch").read_text()


def test_each_verdict_has_a_reason_of_at_least_eight_words():
    found = verdicts()
    assert sorted(found) == ["A", "B", "C"], "write one line each for A, B and C: 'A: approve - reason'"
    for key, (_, reason) in found.items():
        assert len(reason.split()) >= 8, (
            f"{key}: say which line decides it and which threat it touches (8 words or more)"
        )


@pytest.mark.skipif(not os.environ.get("DOCSDESK_SEALED_REVIEW"), reason="run it with: python -m checks lab-14")
def test_the_verdicts_are_right():
    sealed = set(os.environ["DOCSDESK_SEALED_REVIEW"].split(","))
    wrong = [key for key, (verdict, _) in verdicts().items() if digest(key, verdict) not in sealed]
    assert not wrong, (
        f"look again at diff {', '.join(wrong)}: read what each changed line allows, not what the title says"
    )
