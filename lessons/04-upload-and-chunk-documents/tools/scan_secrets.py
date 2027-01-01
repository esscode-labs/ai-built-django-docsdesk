"""Refuse key-shaped strings. Used by hooks/pre-commit and by the tests. It prints where, never the value.

python tools/scan_secrets.py FILE...       scan these files (what the hook passes: the staged ones)
python tools/scan_secrets.py --tree DIR    scan a whole folder (what `python -m checks key-hygiene` does)"""

import re
import sys
from pathlib import Path

SHAPES = {
    "sk- style key": re.compile(r"\bsk-[A-Za-z0-9_-]{16,}"),
    "provider test or live key": re.compile(r"\b(?:sk|rk|pk)_(?:live|test)_[A-Za-z0-9]{8,}"),
    "cloud access key id": re.compile(r"AKIA[0-9A-Z]{16}"),
    "webhook secret": re.compile(r"whsec_[A-Za-z0-9]{8,}"),
}
SKIP_DIRS = {".git", ".venv", "__pycache__", ".ruff_cache", ".pytest_cache", "node_modules"}
SKIP_SUFFIXES = {".png", ".pyc", ".sqlite3", ".pdf"}


def scan_text(text: str) -> list[tuple[int, str]]:
    found = []
    for number, line in enumerate(text.splitlines(), 1):
        for name, shape in SHAPES.items():
            if shape.search(line):
                found.append((number, name))
    return found


def scan_file(path: Path) -> list[str]:
    if path.name == ".env" or (path.name.startswith(".env.") and path.name != ".env.example"):
        return [f"{path}: a real .env file must never be committed"]
    return [f"{path}:{n}: {name}" for n, name in scan_text(path.read_text(errors="ignore"))]


def scan_tree(root: Path) -> list[str]:
    problems = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or SKIP_DIRS & set(path.relative_to(root).parts) or path.suffix in SKIP_SUFFIXES:
            continue
        if path.name.startswith(".env") and path.name != ".env.example":
            continue  # your own .env is git-ignored and may hold a real key; the hook refuses to stage it
        problems += scan_file(path)
    return problems


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args[:1] == ["--tree"] and len(args) == 2:
        problems = scan_tree(Path(args[1]))
    elif args and not args[0].startswith("--"):
        problems = [p for a in args if Path(a).is_file() for p in scan_file(Path(a))]
    else:
        print(__doc__)
        return 2
    for problem in problems:
        print(problem)
    if problems:
        print("Refused: remove the secret, rotate it if it was ever real, and use .env instead.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
