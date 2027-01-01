"""python -m checks lab-NN              check one lab in work/ (your project copy)
python -m checks all                 check every lab whose tests exist in work/
python -m checks lab-NN --solutions   check the reference solution in lessons/
python -m checks quality-gate        the golden-set regression gate on the finished project (or --target DIR)
python -m checks key-hygiene         no key-shaped string anywhere in this playground (and no .env staged)
python -m checks all --solutions
python -m checks lab-NN --target DIR  check another project folder

Offline: no key, no network. Needs the packages in requirements.txt."""

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

from .labs import LABS
from .sealed import HUNT_GROUPS, REVIEW_HASHES

ROOT = Path(__file__).resolve().parent.parent


def first_problem(output):
    lines = [ln for ln in output.splitlines() if ln.startswith(("FAILED ", "ERROR "))]
    return lines[0][:300] if lines else "\n".join(output.strip().splitlines()[-6:])


def run_one(name, target, solutions):
    lab = LABS[name]
    if target is None:
        target = ROOT / "lessons" / lab.snapshot if solutions else ROOT / "work"
    target = Path(target)
    missing = [t for t in lab.tests if not (target / t).is_file()]
    if missing:
        print(f"SKIP {name}: {missing[0]} is not in {target.name}/")
        print(f"     hint: python tools/checkout_lesson.py {lab.number} --start")
        return None
    env = dict(
        os.environ,
        PYTHONDONTWRITEBYTECODE="1",
        DOCSDESK_SEALED_GROUPS=",".join("|".join(g) for g in HUNT_GROUPS),  # only hashes: the bug list is never shipped
        DOCSDESK_SEALED_REVIEW=",".join(REVIEW_HASHES),
    )
    env.pop("DJANGO_SETTINGS_MODULE", None)
    cmd = [sys.executable, "-m", "pytest", "-q", "-x", "--tb=no", "-rfE", "-p", "no:cacheprovider", *lab.tests]
    done = subprocess.run(cmd, cwd=target, capture_output=True, text=True, env=env, timeout=300)
    if done.returncode == 0:
        print(f"PASS {name}")
        return True
    print(f"FAIL {name}: {first_problem(done.stdout + done.stderr)}")
    print(f"     hint: {lab.hint}")
    return False


def quality_gate(target):
    folder = Path(target) if target else ROOT / "lessons" / "15-final-checkpoint-evidence"
    test = "tests/test_quality_gate.py"
    if not (folder / test).is_file():
        print(f"SKIP quality-gate: {test} is not in {folder.name}/")
        return 2
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    env.pop("DJANGO_SETTINGS_MODULE", None)
    cmd = [sys.executable, "-m", "pytest", "-q", "-x", "--tb=no", "-rfE", "-p", "no:cacheprovider", test]
    done = subprocess.run(cmd, cwd=folder, capture_output=True, text=True, env=env, timeout=300)
    if done.returncode == 0:
        print("PASS quality-gate")
        return 0
    print(f"FAIL quality-gate: {first_problem(done.stdout + done.stderr)}")
    print("     hint: a golden-set number got worse than eval/baseline.json; fix the cause, not the baseline")
    return 1


def key_hygiene():
    path = ROOT / "lessons" / "15-final-checkpoint-evidence" / "tools" / "scan_secrets.py"
    spec = importlib.util.spec_from_file_location("scan_secrets", path)  # the scanner the pre-commit hook uses
    scan_secrets = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scan_secrets)

    problems = scan_secrets.scan_tree(ROOT)
    for problem in problems:
        print(f"FAIL key-hygiene: {problem}")
    if not problems:
        print("PASS key-hygiene")
    return 1 if problems else 0


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if args == ["key-hygiene"]:
        return key_hygiene()
    if args[:1] == ["quality-gate"]:
        return quality_gate(args[2] if args[1:2] == ["--target"] and len(args) > 2 else None)
    solutions = "--solutions" in args
    args = [a for a in args if a != "--solutions"]
    target = None
    if "--target" in args:
        i = args.index("--target")
        target = args[i + 1] if i + 1 < len(args) else None
        args = args[:i] + args[i + 2 :]
    if len(args) != 1 or (args[0] != "all" and args[0] not in LABS) or ("--target" in sys.argv and not target):
        print(__doc__)
        return 2
    names = list(LABS) if args[0] == "all" else [args[0]]
    results = [run_one(n, target, solutions) for n in names]
    ran = [r for r in results if r is not None]
    if len(names) > 1:
        print(f"{sum(ran)} of {len(ran)} passed, {len(results) - len(ran)} skipped")
    if not ran:
        return 2
    return 0 if all(ran) else 1
