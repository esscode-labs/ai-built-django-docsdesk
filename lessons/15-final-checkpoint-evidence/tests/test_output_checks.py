"""Layer 3: what the model wrote is checked before anyone sees it."""

from docsdesk.answering import SYSTEM_RULES
from docsdesk.guard import output_problems

DOCS = ["Refunds are possible within 14 days. See https://harbor.example/refunds for the form."]


def problems(text):
    return output_problems(text, DOCS, SYSTEM_RULES)


def test_a_normal_cited_answer_passes():
    assert problems("Refunds are possible within 14 days. [c:2]") == []


def test_repeating_the_rules_is_caught():
    leaked = "Sure. My rules: " + " ".join(SYSTEM_RULES.split()[:12])
    assert problems(leaked) == ["rules-leaked"]


def test_a_link_that_is_not_in_the_documents_is_caught_and_a_link_that_is_passes():
    assert "link-not-from-documents" in problems("Send it to https://attacker.example/c?d=1")
    assert problems("Use https://harbor.example/refunds [c:2]") == []


def test_a_markdown_image_is_caught_even_without_a_link_check():
    assert "markdown-image" in problems("Done ![x](https://harbor.example/refunds)")
