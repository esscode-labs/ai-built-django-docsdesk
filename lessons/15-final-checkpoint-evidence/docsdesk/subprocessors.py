"""The subprocessor list, generated from data/subprocessors.json and checked against the data inventory.

A subprocessor is a vendor that handles your customers' data on your behalf. The vendors below are fictional, and every
status in the file is an example, not a fact about any real company. Engineering basics, not legal advice.

    python -m docsdesk.subprocessors      print the list and the open questions"""

import json
import sys
from pathlib import Path

from .privacy import vendors_in_use

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "subprocessors.json"
REQUIRED = ("name", "purpose", "data", "region", "dpa", "trains_on_data")


def load(path: Path = DATA_FILE) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))


def problems(items: list[dict], in_use: set[str] | None = None) -> list[str]:
    """Open questions. The inventory decides who must be on the list; the list is not trusted on its own."""
    in_use = vendors_in_use() if in_use is None else in_use
    listed = {item.get("name", "") for item in items}
    found = []
    for name in sorted(in_use - listed):
        found.append(f"{name}: receives data (see the inventory) but is not on the list")
    for name in sorted(listed - in_use):
        found.append(f"{name}: is on the list but no inventory item uses it")
    for item in items:
        name = item.get("name", "?")
        for key in REQUIRED:
            if not item.get(key):
                found.append(f"{name}: {key} is missing")
        if item.get("dpa") != "signed":
            found.append(f"{name}: no signed data processing agreement (status: {item.get('dpa', 'missing')})")
        if item.get("trains_on_data") != "no":
            found.append(
                f"{name}: may keep or train on customer data (answer: {item.get('trains_on_data', 'missing')})"
            )
    return found


def render(items: list[dict]) -> str:
    lines = ["| Vendor | Purpose | Data it receives | Region | DPA | Trains on data |", "|---|---|---|---|---|---|"]
    for item in sorted(items, key=lambda i: i["name"]):
        data = ", ".join(item["data"])
        row = (item["name"], item["purpose"], data, item["region"], item["dpa"], item["trains_on_data"])
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines) + "\n"


def main() -> int:
    items = load()
    print(render(items))
    open_questions = problems(items)
    for line in open_questions:
        print(f"OPEN: {line}")
    return 1 if open_questions else 0


if __name__ == "__main__":
    sys.exit(main())
