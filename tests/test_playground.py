"""Tests of the playground itself: every starter fails with a hint, every solution passes, no secrets are shipped."""

import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from checks.labs import LABS
from tools import checkout_lesson, hunt_traps, start_hunt

ROOT = Path(__file__).resolve().parent.parent
LAB_NAMES = sorted(LABS)


def run(*args, cwd=ROOT):
    return subprocess.run([sys.executable, *args], cwd=cwd, capture_output=True, text=True, timeout=600)


def stage(tmp_path, number, start):
    target = tmp_path / "work"
    checkout_lesson.ROOT = tmp_path  # keep the real work/ folder untouched
    (tmp_path / "lessons").symlink_to(ROOT / "lessons")
    (tmp_path / "labs").symlink_to(ROOT / "labs")
    args = [str(number)] + (["--start"] if start else [])
    assert checkout_lesson.main(args) == 0
    return target


@pytest.fixture(autouse=True)
def _restore_root():
    original = checkout_lesson.ROOT
    yield
    checkout_lesson.ROOT = original


@pytest.mark.parametrize("name", LAB_NAMES)
def test_starter_fails_with_a_hint(tmp_path, name):
    if name == "lab-13":  # the hunt starts from the packed traps, not from a starter folder
        (tmp_path / "lessons").symlink_to(ROOT / "lessons")
        (tmp_path / "hunt").symlink_to(ROOT / "hunt")
        assert start_hunt.start(tmp_path) == 0
        target = tmp_path / "work"
    else:
        target = stage(tmp_path, LABS[name].number, start=True)
    done = run("-m", "checks", name, "--target", str(target))
    assert done.returncode == 1, done.stdout + done.stderr
    assert f"FAIL {name}" in done.stdout and "hint:" in done.stdout


@pytest.mark.parametrize("name", LAB_NAMES)
def test_solution_passes(name):
    done = run("-m", "checks", name, "--solutions")
    assert done.returncode == 0, done.stdout + done.stderr
    assert f"PASS {name}" in done.stdout


def test_all_solutions_pass():
    done = run("-m", "checks", "all", "--solutions")
    assert done.returncode == 0, done.stdout
    assert f"{len(LAB_NAMES)} of {len(LAB_NAMES)} passed" in done.stdout


def test_key_hygiene_check_passes():
    done = run("-m", "checks", "key-hygiene")
    assert done.returncode == 0 and "PASS key-hygiene" in done.stdout, done.stdout


@pytest.mark.parametrize("snapshot", sorted(p.name for p in (ROOT / "lessons").iterdir() if p.is_dir()))
def test_every_snapshot_runs_pytest_green(snapshot):
    done = run("-m", "pytest", "-q", "-p", "no:cacheprovider", cwd=ROOT / "lessons" / snapshot)
    assert done.returncode == 0, done.stdout[-1500:]


def test_checkout_refuses_a_non_empty_work_folder(tmp_path):
    stage(tmp_path, 1, start=False)
    checkout_lesson.ROOT = tmp_path
    assert checkout_lesson.main(["2"]) == 1
    assert checkout_lesson.main(["2", "--force"]) == 0


KEY_SHAPES = [
    r"sk-[A-Za-z0-9]{16,}",
    r"\b(?:sk|rk|pk)_(?:live|test)_[A-Za-z0-9]{8,}",
    r"AKIA[0-9A-Z]{16}",
    r"whsec_[A-Za-z0-9]{8,}",
]


def test_no_key_shaped_strings_are_shipped():
    hits = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(p in {"work", "__pycache__", ".git", ".venv"} for p in path.parts):
            continue
        if path.suffix in {".png", ".pyc"}:
            continue
        text = path.read_text(errors="ignore")
        for shape in KEY_SHAPES:
            if re.search(shape, text) and path.name != "test_playground.py":
                hits.append((str(path.relative_to(ROOT)), shape))
    assert not hits, hits


def test_no_env_file_is_shipped():
    assert not [p for p in ROOT.rglob(".env") if "work" not in p.parts]


def test_first_half_traps_apply_to_the_clean_snapshot_and_hide_from_the_tests(tmp_path):
    snapshot = next(p for p in (ROOT / "lessons").iterdir() if p.name.startswith("06-"))
    project = tmp_path / "project"
    shutil.copytree(snapshot, project, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".ruff_cache"))
    assert hunt_traps.apply_traps(project) == 5
    done = run("-m", "pytest", "-q", "-p", "no:cacheprovider", cwd=project)
    assert done.returncode == 0, "the planted traps must not fail the project's own tests: " + done.stdout[-800:]


def test_final_hunt_traps_apply_to_the_clean_hunt_snapshot_and_hide_from_the_tests(tmp_path):
    snapshot = next(p for p in (ROOT / "lessons").iterdir() if p.name.startswith("13-"))
    project = tmp_path / "project"
    shutil.copytree(snapshot, project, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".ruff_cache"))
    assert hunt_traps.apply_traps(project, ROOT / "hunt" / "hunt-final.pack") == 6
    done = run("-m", "pytest", "-q", "-p", "no:cacheprovider", cwd=project)
    assert done.returncode == 0, "the planted traps must not fail the project's own tests: " + done.stdout[-800:]


def test_the_quality_gate_check_passes_on_the_finished_project():
    done = run("-m", "checks", "quality-gate")
    assert done.returncode == 0 and "PASS quality-gate" in done.stdout, done.stdout


def test_final_traps_are_packed_not_browsable():
    pack = (ROOT / "hunt" / "hunt-final.pack").read_text()
    assert "for_customer" not in pack and "def " not in pack and "origin_allowed" not in pack
    assert len(hunt_traps.unpack(pack)) == 6


def test_traps_are_packed_not_browsable():
    pack = (ROOT / "hunt" / "hunt-traps.pack").read_text()
    assert "for_customer" not in pack and "def " not in pack
    assert len(hunt_traps.unpack(pack)) == 5
    assert not list(ROOT.rglob("hunt-*.py"))
