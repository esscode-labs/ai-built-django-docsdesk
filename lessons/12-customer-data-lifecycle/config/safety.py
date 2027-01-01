"""Small guards that run at start-up. A sentence in a document cannot stop a mistake; these can."""

from django.core.exceptions import ImproperlyConfigured

MODES = ("offline", "online")


def check_mode(mode: str, api_key: str, model_name: str) -> str:
    """Offline is the default. Online needs a key and a model name, both from .env, and nothing else changes."""
    if mode not in MODES:
        raise ImproperlyConfigured(f"DOCSDESK_MODE must be one of {MODES}")
    if mode == "online" and not (api_key and model_name):
        raise ImproperlyConfigured("Online mode needs MODEL_API_KEY and MODEL_NAME in your .env file")
    return mode
