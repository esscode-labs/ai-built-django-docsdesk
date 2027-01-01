"""The per-run cap lives in the adapter wrapper, not in the prompt. The check runs BEFORE the model call."""

from .adapter import Completion, ModelAdapter, Prompt, count_tokens


class BudgetExceeded(Exception):
    pass


class RunBudget:
    def __init__(self, cap_tokens: int):
        self.cap = cap_tokens
        self.used = 0

    def check(self, planned_tokens: int) -> None:
        """Refuse when the tokens already used plus the tokens this call may use go over the cap."""
        if self.used + planned_tokens > self.cap:
            raise BudgetExceeded(f"run cap of {self.cap} tokens would be exceeded")

    def record(self, completion: Completion) -> None:
        self.used += completion.tokens_in + completion.tokens_out


class CappedAdapter:
    def __init__(self, inner: ModelAdapter, budget: RunBudget):
        self.inner = inner
        self.budget = budget

    def complete(self, prompt: Prompt, max_tokens: int) -> Completion:
        self.budget.check(count_tokens(prompt.render()) + max_tokens)
        completion = self.inner.complete(prompt, max_tokens)
        self.budget.record(completion)
        return completion
