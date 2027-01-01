"""D5: the key never prints, never logs, never reaches a commit. The hook and the scanner are tested with samples."""

import logging
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from django.core.exceptions import ImproperlyConfigured

from config.safety import check_mode
from docsdesk.ai.secret import Secret
from tools import scan_secrets

ROOT = Path(__file__).resolve().parent.parent
FAKE_KEY = "sk-" + "a1B2c3D4" * 4  # built at run time so this file holds no key-shaped text


def test_secret_prints_masked_everywhere(caplog):
    secret = Secret(FAKE_KEY)
    with caplog.at_level(logging.INFO):
        logging.getLogger("t").info("key is %s and %r and %s", secret, secret, f"{secret}")
    assert FAKE_KEY not in caplog.text and FAKE_KEY not in repr(secret) and FAKE_KEY not in str(secret)
    assert secret.reveal() == FAKE_KEY


def test_secret_cannot_be_pickled_into_a_cache():
    import pickle

    with pytest.raises(TypeError):
        pickle.dumps(Secret(FAKE_KEY))


def test_online_mode_without_a_key_or_model_refuses_to_start():
    with pytest.raises(ImproperlyConfigured):
        check_mode("online", "", "")
    with pytest.raises(ImproperlyConfigured):
        check_mode("online", FAKE_KEY, "")
    assert check_mode("offline", "", "") == "offline"
    with pytest.raises(ImproperlyConfigured):
        check_mode("surprise", "", "")


def test_settings_in_tests_hold_no_key(settings):
    assert not settings.MODEL_API_KEY and settings.DOCSDESK_MODE == "offline"


def test_scanner_flags_key_shapes_and_prints_no_value(capsys, tmp_path):
    bad = tmp_path / "notes.txt"
    bad.write_text(f"token = {FAKE_KEY}\n")
    assert scan_secrets.main([str(bad)]) == 1
    out = capsys.readouterr().out
    assert "notes.txt:1" in out and FAKE_KEY not in out


def test_scanner_accepts_the_redacted_placeholder(tmp_path):
    ok = tmp_path / "ok.txt"
    ok.write_text("MODEL_API_KEY=sk-...REDACTED\n")
    assert scan_secrets.main([str(ok)]) == 0


def test_the_project_itself_has_no_key_shaped_string():
    assert scan_secrets.scan_tree(ROOT) == []


def test_env_file_is_ignored_and_not_shipped():
    assert ".env" in (ROOT / ".gitignore").read_text().split()
    assert not [p for p in ROOT.rglob(".env") if ".git" not in p.parts]


def test_the_pre_commit_hook_refuses_a_staged_key(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    env = dict(os.environ, PYTHON=sys.executable, GIT_CONFIG_GLOBAL=os.devnull)
    run = lambda *a: subprocess.run(a, cwd=repo, env=env, capture_output=True, text=True)  # noqa: E731
    run("git", "init", "-q")
    (repo / "tools").mkdir()
    shutil.copy(ROOT / "tools" / "scan_secrets.py", repo / "tools")
    shutil.copy(ROOT / "hooks" / "pre-commit", repo / "pre-commit")
    (repo / "good.py").write_text("x = 1\n")
    run("git", "add", "good.py")
    assert run("sh", "pre-commit").returncode == 0
    (repo / "bad.py").write_text(f"KEY = '{FAKE_KEY}'\n")
    run("git", "add", "bad.py")
    refused = run("sh", "pre-commit")
    assert refused.returncode == 1 and "bad.py:1" in refused.stdout and FAKE_KEY not in refused.stdout
