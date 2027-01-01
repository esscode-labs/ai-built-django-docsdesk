"""Settings for tests and offline labs: SQLite in memory, no network, offline mode, no key."""

import os

os.environ.setdefault("SECRET_KEY", "test-only-not-a-secret")
os.environ["DOCSDESK_MODE"] = "offline"
os.environ["MODEL_API_KEY"] = ""
os.environ["MODEL_NAME"] = ""

from .base import *  # noqa: E402, F403

DEBUG = False
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]  # fast, tests only
