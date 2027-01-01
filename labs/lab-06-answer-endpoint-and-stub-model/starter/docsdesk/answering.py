"""The answer pipeline: retrieve, answer only from what was retrieved, and cite it. No source means no answer."""

import logging
import re
import secrets

from django.conf import settings

from .ai.adapter import ModelAdapter, Prompt
from .models import Answer, Conversation
from .retrieval import retrieve

logger = logging.getLogger(__name__)

SYSTEM_RULES = (
    "You answer support questions using only the numbered context. Cite the chunk ids you used like [c:12]. "
    "If the context does not contain the answer, say you do not know."
)
NO_SOURCE_TEXT = "I do not know. I could not find this in the documents."
CITATION = re.compile(r"\[c:(\d+)\]")


def cited_ids(text: str) -> list[int]:
    """Chunk ids named in the text, in order, without repeats."""
    seen: list[int] = []
    for match in CITATION.finditer(text):
        value = int(match.group(1))
        if value not in seen:
            seen.append(value)
    return seen


def conversation_for(customer, visitor_token: str = "") -> Conversation:
    token = visitor_token[:64] or secrets.token_urlsafe(12)
    conversation, _ = Conversation.objects.get_or_create(customer=customer, visitor_token=token)
    return conversation


def answer_question(customer, question: str, adapter: ModelAdapter, visitor_token: str = "") -> Answer:
    """Always returns a saved Answer. Without a supporting chunk the model is not even called."""
    conversation = conversation_for(customer, visitor_token)
    hits = retrieve(customer, question)
    text, cited, flagged, tokens_in, tokens_out = NO_SOURCE_TEXT, [], False, 0, 0
    # TODO (lab 6): with no hits do not call the model. This version always calls it.
    if True:
        prompt = Prompt(SYSTEM_RULES, tuple((h.chunk_id, h.text) for h in hits), question)
        completion = adapter.complete(prompt, settings.ANSWER_MAX_TOKENS)
        tokens_in, tokens_out = completion.tokens_in, completion.tokens_out
        allowed = {h.chunk_id for h in hits}
        cited = [i for i in cited_ids(completion.text) if i in allowed]
        if cited:
            text = completion.text
        else:
            flagged = True  # the model answered without a valid citation: say so, do not pass its text on
    logger.info("answer customer=%s question_len=%s cited=%s flagged=%s", customer.pk, len(question), cited, flagged)
    return Answer.objects.create(
        customer=customer,
        conversation=conversation,
        question=question,
        text=text,
        cited_chunk_ids=cited,
        tokens_in=tokens_in,
        tokens_out=tokens_out,
        flagged=flagged,
    )
