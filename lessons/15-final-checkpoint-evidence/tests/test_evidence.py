"""EVIDENCE.md is checked like code: every threat has a real test, a command, layers and an honest limit."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THREATS = [f"D{i}" for i in range(1, 10)]


def entries():
    text = (ROOT / "EVIDENCE.md").read_text()
    found = {}
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        head, _, body = block.partition("\n")
        m = re.match(r"(D\d+)\s", head)
        if m:
            found[m.group(1)] = dict(re.findall(r"^- (Test|Command|Layers|Not proven here):\s*(.*)$", body, flags=re.M))
    return found


def threat_status():
    text = (ROOT / "THREATS.md").read_text()
    return {m.group(1): m.group(2) for m in re.finditer(r"^## (D\d+)\s.*?^- Status:\s*(\w+)", text, flags=re.M | re.S)}


def test_every_threat_has_an_entry_with_all_four_lines():
    found = entries()
    for tid in THREATS:
        assert tid in found, f"{tid}: add an entry (Test, Command, Layers, Not proven here)"
        for key in ("Test", "Command", "Layers", "Not proven here"):
            assert (
                len(found[tid].get(key, "").split()) >= (1 if key == "Test" else 2) and "TODO" not in found[tid][key]
            ), f"{tid}: write {key}"


def test_every_named_test_exists_unless_the_threat_is_still_open():
    status = threat_status()
    for tid, fields in entries().items():
        ref = fields.get("Test", "")
        if ref.startswith("none"):
            assert status.get(tid) == "open", f"{tid}: 'none' is allowed only while the threat's Status is open"
            continue
        path, _, name = ref.partition("::")
        assert (ROOT / path).is_file(), f"{tid}: {path} does not exist"
        assert f"def {name}(" in (ROOT / path).read_text(), f"{tid}: {name} is not in {path}"


def test_not_proven_here_says_something_real():
    for tid, fields in entries().items():
        assert len(fields["Not proven here"].split()) >= 6, f"{tid}: 'Not proven here' needs a real limit"


def test_there_are_at_least_three_open_risks_in_plain_words():
    text = (ROOT / "EVIDENCE.md").read_text()
    risks = text.partition("## Open risks")[2]
    assert len(re.findall(r"^- ", risks, flags=re.M)) >= 3
