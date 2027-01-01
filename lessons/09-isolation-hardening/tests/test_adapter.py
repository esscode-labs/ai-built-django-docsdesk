"""One interface, an offline stub by default, and an online adapter that is tested without a network."""

from types import SimpleNamespace

import pytest

from docsdesk.ai.adapter import ModelError, Prompt
from docsdesk.ai.online import OnlineModel
from docsdesk.ai.secret import Secret
from docsdesk.ai.stub import StubModel

PROMPT = Prompt(
    system="Use only the context.",
    context=((7, "Refunds are possible within 14 days. Gift cards never expire."),),
    question="How long do I have for a refund?",
)


def test_stub_is_deterministic_and_cites():
    first, second = StubModel().complete(PROMPT, 40), StubModel().complete(PROMPT, 40)
    assert first == second
    assert first.text == "Refunds are possible within 14 days. [c:7]"


def test_stub_has_misbehaving_modes_for_tests():
    assert "[c:" not in StubModel("no_cite").complete(PROMPT, 40).text
    assert "[c:999999]" in StubModel("invent").complete(PROMPT, 40).text


class FakeClient:
    """Shaped like the provider client: messages.create(...) returns content blocks and usage."""

    def __init__(self, fail=False):
        self.fail, self.seen = fail, None
        self.messages = SimpleNamespace(create=self._create)

    def _create(self, **kwargs):
        self.seen = kwargs
        if self.fail:
            raise RuntimeError("boom")
        return SimpleNamespace(
            content=[SimpleNamespace(type="text", text="Hello [c:7]")],
            usage=SimpleNamespace(input_tokens=11, output_tokens=3),
        )


def test_online_adapter_maps_the_reply_without_a_network():
    client = FakeClient()
    model = OnlineModel(Secret("placeholder"), "any-model-name", client=client)
    completion = model.complete(PROMPT, 40)
    assert (completion.text, completion.tokens_in, completion.tokens_out) == ("Hello [c:7]", 11, 3)
    assert client.seen["model"] == "any-model-name" and client.seen["max_tokens"] == 40


def test_online_error_message_has_no_key_and_no_prompt():
    key = Secret("placeholder-secret-value")
    model = OnlineModel(key, "any-model-name", client=FakeClient(fail=True))
    with pytest.raises(ModelError) as caught:
        model.complete(PROMPT, 40)
    text = str(caught.value)
    assert "placeholder-secret-value" not in text and "refund" not in text.lower()
