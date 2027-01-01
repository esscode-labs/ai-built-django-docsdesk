"""D4: the cap is enforced in the adapter, before the call, and the offline stub proves it."""

import pytest

from docsdesk.ai import build_adapter
from docsdesk.ai.adapter import Prompt, count_tokens
from docsdesk.ai.budget import BudgetExceeded, CappedAdapter, RunBudget
from docsdesk.ai.stub import StubModel

PROMPT = Prompt(
    system="Use only the context.", context=((1, "Opening hours are 8 to 6."),), question="What are the opening hours?"
)


def test_call_inside_the_cap_runs_and_is_counted():
    stub = StubModel()
    adapter = CappedAdapter(stub, RunBudget(500))
    completion = adapter.complete(PROMPT, 50)
    assert "[c:1]" in completion.text
    assert stub.calls == 1
    assert adapter.budget.used == completion.tokens_in + completion.tokens_out


def test_call_over_the_cap_is_refused_before_the_model_runs():
    stub = StubModel()
    planned = count_tokens(PROMPT.render()) + 50
    adapter = CappedAdapter(stub, RunBudget(planned - 1))
    with pytest.raises(BudgetExceeded):
        adapter.complete(PROMPT, 50)
    assert stub.calls == 0, "the cap must be checked before the call, not after"


def test_the_second_call_is_refused_when_the_first_used_the_room():
    stub = StubModel()
    adapter = CappedAdapter(stub, RunBudget(count_tokens(PROMPT.render()) * 2 + 20))
    adapter.complete(PROMPT, 30)
    with pytest.raises(BudgetExceeded):
        adapter.complete(PROMPT, 30)
    assert stub.calls == 1


def test_build_adapter_is_offline_and_capped_by_default(settings):
    assert settings.DOCSDESK_MODE == "offline"
    adapter = build_adapter()
    assert isinstance(adapter, CappedAdapter) and isinstance(adapter.inner, StubModel)
    assert adapter.budget.cap == settings.RUN_TOKEN_CAP
