"""Settings shared by every environment. Real values come from the environment (.env), never from this file."""

from decimal import Decimal
from pathlib import Path

import environ

from config.safety import check_mode
from docsdesk.ai.secret import Secret

BASE_DIR = Path(__file__).resolve().parent.parent.parent

env = environ.Env()
env_file = BASE_DIR / ".env"
if env_file.exists():
    environ.Env.read_env(env_file)

SECRET_KEY = env("SECRET_KEY")
DEBUG = False
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])

DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
]
THIRD_PARTY_APPS: list[str] = []
LOCAL_APPS = ["accounts", "docsdesk"]
INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

AUTH_USER_MODEL = "accounts.User"  # email is the login; set before the first migration

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# The model behind one interface. Offline is the default: a stub, no key, no network (lecture 3.2).
MODEL_API_KEY = Secret(env("MODEL_API_KEY", default=""))  # wrapped: it prints as Secret(***)
MODEL_NAME = env("MODEL_NAME", default="")  # no default on purpose: you choose it in .env
DOCSDESK_MODE = check_mode(env("DOCSDESK_MODE", default="offline"), MODEL_API_KEY.reveal(), MODEL_NAME)
RUN_TOKEN_CAP = env.int("RUN_TOKEN_CAP", default=2000)  # per run, checked before each model call
ANSWER_MAX_TOKENS = env.int("ANSWER_MAX_TOKENS", default=300)

# Uploads and retrieval limits (lectures 3.4 and 3.5). Small on purpose: this is a training project.
DOC_MAX_BYTES = env.int("DOC_MAX_BYTES", default=100_000)
DOC_MAX_CHUNKS = env.int("DOC_MAX_CHUNKS", default=200)
CHUNK_MAX_WORDS = env.int("CHUNK_MAX_WORDS", default=60)
CHUNK_OVERLAP_WORDS = env.int("CHUNK_OVERLAP_WORDS", default=10)
RETRIEVAL_TOP_K = 3
RETRIEVAL_MIN_COVERAGE = 0.5  # at least half of the question's content words must appear in a chunk

# The widget endpoint (lecture 3.7): requests per window, per visitor address and per customer.
RATE_WINDOW_SECONDS = env.int("RATE_WINDOW_SECONDS", default=60)
RATE_PER_CLIENT = env.int("RATE_PER_CLIENT", default=10)
RATE_PER_CUSTOMER = env.int("RATE_PER_CUSTOMER", default=60)

# Cost (lecture 3.11). FICTIONAL demo rates in cents per 1000 tokens: use your provider's rates from its pricing page.
COST_IN_CENTS_PER_1K = Decimal(env("COST_IN_CENTS_PER_1K", default="0.05"))
COST_OUT_CENTS_PER_1K = Decimal(env("COST_OUT_CENTS_PER_1K", default="0.15"))
GLOBAL_MONTHLY_CAP_CENTS = Decimal(env("GLOBAL_MONTHLY_CAP_CENTS", default="5000"))  # across all customers

# Customer data (lecture 3.12). Retention in days; the numbers are examples: your own rules come from your own
# promises to your customers, and from a lawyer where the law applies. Engineering basics, not legal advice.
RETENTION_DAYS = {
    "answers": env.int("RETENTION_ANSWERS_DAYS", default=30),
    "conversations": env.int("RETENTION_CONVERSATIONS_DAYS", default=30),
    "event_log": env.int("RETENTION_LOG_DAYS", default=14),
}
EVENT_LOG_PATH = env("EVENT_LOG_PATH", default=str(BASE_DIR / "var" / "events.jsonl"))
