"""THREATS.md is checked like code: every threat has a defence, a test idea, a lecture and a status."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_LECTURES = {
    "D1": {"3.3", "3.5", "3.9"},
    "D2": {"3.8"},
    "D3": {"3.6", "3.10"},
    "D4": {"3.2", "3.11"},
    "D5": {"3.2"},
    "D6": {"3.6"},
    "D7": {"3.4"},
    "D8": {"3.7"},
}


def parse():
    text = (ROOT / "THREATS.md").read_text()
    threats = {}
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        head, _, body = block.partition("\n")
        m = re.match(r"(D\d+)\s+(.+)", head)
        if not m:
            continue
        fields = dict(re.findall(r"^- (Risk|Defence|Test idea|Lecture|Status):\s*(.*)$", body, flags=re.M))
        threats[m.group(1)] = fields
    return threats


def test_nine_threats_at_least():
    assert len(parse()) >= 9, "the list needs D1 to D8 and at least one threat of your own (D9)"


def test_every_threat_is_complete():
    for tid, f in parse().items():
        for key in ("Risk", "Defence", "Test idea"):
            value = f.get(key, "").strip()
            assert value and "TODO" not in value and len(value.split()) >= 4, (
                f"{tid}: write the {key} line (4 words or more)"
            )
        assert f.get("Status") in {"open", "partial", "done"}, f"{tid}: Status must be open, partial or done"
        assert re.fullmatch(r"3\.\d{1,2}", f.get("Lecture", "")), f"{tid}: Lecture must look like 3.5"


def test_threats_point_at_the_right_lecture():
    threats = parse()
    for tid, allowed in EXPECTED_LECTURES.items():
        assert tid in threats, f"{tid} is missing"
        assert threats[tid]["Lecture"] in allowed, f"{tid}: Lecture should be one of {sorted(allowed)}"
