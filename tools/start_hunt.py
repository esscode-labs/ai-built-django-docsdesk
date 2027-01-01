"""Start lab 13 (the hunt): python tools/start_hunt.py [--force]

Puts the clean lesson 13 snapshot into work/, then lays the six planted defects over it as small patches. The patches
ship packed in hunt/hunt-final.pack, so the buggy code is not sitting in the folder tree for you to browse. This is a
courtesy against casual spoilers, not security: the packing is plain zlib and base64, and the file is in the
repository. Do not unpack it by hand; the point of the lab is to find the defects."""

import shutil
import sys
from pathlib import Path

from tools import hunt_traps

ROOT = Path(__file__).resolve().parent.parent
IGNORE = shutil.ignore_patterns("__pycache__", ".pytest_cache", ".ruff_cache", "db.sqlite3", ".env")


def start(root: Path = ROOT, force: bool = False) -> int:
    snaps = sorted(p for p in (root / "lessons").iterdir() if p.is_dir() and p.name.startswith("13-"))
    pack = root / "hunt" / "hunt-final.pack"
    if not snaps or not pack.is_file():
        print("Lesson 13 snapshot or hunt/hunt-final.pack is missing")
        return 1
    work = root / "work"
    if work.exists() and any(work.iterdir()):
        if not force:
            print("work/ is not empty. Save what you need, then run again with --force (it replaces work/).")
            return 1
        shutil.rmtree(work)
    shutil.copytree(snaps[0], work, ignore=IGNORE)
    count = hunt_traps.apply_traps(work, pack)
    for rel, text in hunt_traps.unpack_all(pack.read_text()).get("files", {}).items():
        (work / rel).write_text(text)
    print(f"work/ now holds the start of lab 13: the lesson 13 snapshot with {count} planted defects laid over it.")
    print("Next: cd work && python -m pytest -q   (then write findings.md, then: python -m checks lab-13)")
    return 0


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if [a for a in args if a != "--force"]:
        print(__doc__)
        return 2
    return start(ROOT, "--force" in args)


if __name__ == "__main__":
    sys.exit(main())
