from django.conf import settings

from .adapter import ModelAdapter
from .budget import CappedAdapter, RunBudget
from .online import OnlineModel
from .stub import StubModel


def build_adapter(inner: ModelAdapter | None = None, cap_tokens: int | None = None) -> CappedAdapter:
    """One adapter per run, always wrapped in the cap. Offline gives the stub; online gives your own key's model."""
    if inner is None:
        if settings.DOCSDESK_MODE == "online":
            inner = OnlineModel(settings.MODEL_API_KEY, settings.MODEL_NAME)
        else:
            inner = StubModel()
    return CappedAdapter(inner, RunBudget(settings.RUN_TOKEN_CAP if cap_tokens is None else cap_tokens))
