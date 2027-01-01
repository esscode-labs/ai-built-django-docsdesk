"""Copy a lesson snapshot into work/ so you can start from a known state.

    python tools/checkout_lesson.py NN           the project as it is AFTER lesson NN (catch up)
    python tools/checkout_lesson.py NN --start   the START of lab NN: the snapshot with the lab's starter files over it
    add --force to replace a work/ folder that is not empty

When this playground is published as its own template repository, each snapshot becomes a git tag (lesson-NN)
and this script is not needed: use git checkout lesson-NN."""

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IGNORE = shutil.ignore_patterns("__pycache__", ".pytest_cache", ".ruff_cache", "db.sqlite3", ".env")


def find(base, prefix):
    found = sorted(p for p in base.iterdir() if p.is_dir() and p.name.startswith(prefix))
    return found[0] if found else None


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    start, force = "--start" in args, "--force" in args
    nums = [a for a in args if not a.startswith("--")]
    if len(nums) != 1 or not nums[0].isdigit():
        print(__doc__)
        return 2
    nn = f"{int(nums[0]):02d}"
    snap = find(ROOT / "lessons", nn + "-")
    if snap is None:
        print(f"No lesson {nn} in lessons/")
        return 1
    work = ROOT / "work"
    if work.exists() and any(work.iterdir()):
        if not force:
            print("work/ is not empty. Save what you need, then run again with --force (it replaces work/).")
            return 1
        shutil.rmtree(work)
    shutil.copytree(snap, work, ignore=IGNORE)
    note = f"lesson {nn} as it is after the lesson"
    if start:
        lab = find(ROOT / "labs", f"lab-{nn}-")
        starter = lab / "starter" if lab else None
        if starter is None or not starter.is_dir():
            print(f"Lesson {nn} has no starter files")
            return 1
        shutil.copytree(starter, work, dirs_exist_ok=True)
        marker = work / ".delete"  # a starter may remove files of the snapshot (one relative path per line)
        if marker.is_file():
            for rel in marker.read_text().split():
                (work / rel).unlink(missing_ok=True)
            marker.unlink()
        note = f"the start of lab {nn}: starter files laid over the lesson {nn} snapshot"
    print(f"work/ now holds {note}.")
    print(f"Next: cd work && python -m pytest -q   (or from this folder: python -m checks lab-{nn})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
