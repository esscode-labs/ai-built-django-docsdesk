"""The optional online adapter, for your own capped key. Offline tests never import the provider package.

Checked against the provider's Python SDK documentation (Anthropic client): Anthropic(api_key=...),
client.messages.create(model, max_tokens, system, messages), reply blocks with type "text", and
usage.input_tokens / usage.output_tokens. Check the docs for your SDK version before relying on this."""

from .adapter import Completion, ModelError, Prompt
from .secret import Secret


class OnlineModel:
    def __init__(self, api_key: Secret, model: str, client=None):
        if client is None:
            import anthropic  # imported only here, so offline mode needs no package and no network

            client = anthropic.Anthropic(api_key=api_key.reveal())
        self.client = client
        self.model = model
        self.api_key = api_key

    def complete(self, prompt: Prompt, max_tokens: int) -> Completion:
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=prompt.system,
                messages=[{"role": "user", "content": prompt.user_text()}],
            )
        except Exception as exc:
            raise ModelError(f"model call failed: {type(exc).__name__}") from None
        text = "".join(block.text for block in message.content if getattr(block, "type", "") == "text")
        return Completion(text, message.usage.input_tokens, message.usage.output_tokens)
