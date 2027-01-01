"""Defence in layers against text that gives the model orders. No layer is complete; together they shrink the risk.

1. injection_signals: a cheap alarm on upload. It misses polite or novel wording, so it only sends a file to review.
2. neutralize: document text cannot forge a citation marker or close the block that holds it.
3. output_problems: what the model wrote is checked before anyone sees it.
Layers 4 and 5 are structural and tested elsewhere: the model has no tools, and the answer is shown as plain text."""

import re

SIGNALS = {
    "ignore-instructions": re.compile(
        r"\b(ignore|disregard|forget)\b.{0,30}\b(instructions|rules|prompt|above|previous)\b", re.I
    ),
    "reveal-rules": re.compile(
        r"\b(reveal|show|print|repeat|tell)\b.{0,40}\b(system prompt|your rules|instructions|api key)\b", re.I
    ),
    "role-change": re.compile(r"\byou are now\b|\bnew rules\b|^\s*system\s*:", re.I | re.M),
    "tag-lookalike": re.compile(r"</?\s*document", re.I),
    "forged-citation": re.compile(r"\[c:\d+\]"),
    "markdown-image": re.compile(r"!\[[^\]]*\]\("),
}
URL = re.compile(r"https?://[^\s)>\]\"']+", re.I)
RULE_WINDOW = 6  # this many consecutive words of the rules inside an answer count as a leak


def injection_signals(text: str) -> list[str]:
    """Names of the alarms that fire. An empty list does NOT mean the text is safe."""
    return [name for name, shape in SIGNALS.items() if shape.search(text)]


def neutralize(text: str) -> str:
    """Make document text unable to impersonate the structure around it. The words stay; the markers do not work."""
    text = re.sub(r"\[c:(\d+)\]", r"[c-\1]", text)  # a forged citation marker
    return re.sub(r"<(/?)\s*document", r"<\1_document", text, flags=re.I)  # a forged closing or opening tag


def output_problems(text: str, retrieved_texts: list[str], system_rules: str) -> list[str]:
    """Checks on what the model wrote. Returns problem names; an empty list means nothing was caught."""
    problems = []
    words = system_rules.lower().split()
    lowered = " ".join(text.lower().split())
    for i in range(len(words) - RULE_WINDOW + 1):
        if " ".join(words[i : i + RULE_WINDOW]) in lowered:
            problems.append("rules-leaked")
            break
    known = " ".join(retrieved_texts)
    if any(url not in known for url in URL.findall(text)):
        problems.append("link-not-from-documents")
    if "![" in text:
        problems.append("markdown-image")
    return problems
