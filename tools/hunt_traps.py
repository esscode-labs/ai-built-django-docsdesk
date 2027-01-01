"""The planted traps for the QA hunt (lecture 3.13) ship packed in hunt/hunt-traps.pack, not as source.

This is a courtesy against casual spoilers, not security: the packing is plain zlib and base64. Do not unpack it
by hand before the hunt; the lab is to find the defects. The tool below lays the traps over a project folder
(work/ in the lab) as small find-and-replace patches, and it refuses to patch a file that does not match."""

import base64
import json
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "hunt" / "hunt-traps.pack"


def unpack_all(text: str) -> dict:
    return json.loads(zlib.decompress(base64.b64decode(text)))


def unpack(text: str) -> list[dict]:
    return unpack_all(text)["traps"]


def apply_traps(project: Path, pack_file: Path = PACK) -> int:
    """Patch the project in place. Returns the number of traps applied; raises if any patch does not fit."""
    traps = unpack(pack_file.read_text())
    for trap in traps:
        for patch in trap["patches"]:
            target = project / patch["path"]
            text = target.read_text()
            if text.count(patch["find"]) != 1:
                raise SystemExit(f"hunt: {patch['path']} does not match; start from a clean snapshot")
            target.write_text(text.replace(patch["find"], patch["replace"]))
    return len(traps)


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: python tools/hunt_traps.py PROJECT_FOLDER   (lays the traps over a clean copy)")
        return 2
    print(f"{apply_traps(Path(args[0]))} traps laid over {args[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
