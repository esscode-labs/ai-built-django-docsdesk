"""D1: the project never reads tenant rows except through for_customer. Checked by reading the code, not by hoping."""

import ast
from pathlib import Path

TENANT_MODELS = {"Document", "Chunk", "Conversation", "Answer", "UsageRecord"}
WRITES_WITH_AN_EXPLICIT_CUSTOMER = {"create", "bulk_create", "get_or_create", "update_or_create"}
APP = Path(__file__).resolve().parent.parent / "docsdesk"


def offending_calls(source: str):
    """Names of calls like Chunk.objects.filter(...) or Chunk._default_manager that skip for_customer."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Attribute) and node.attr in {"_default_manager", "_base_manager"}:
            found.append((node.lineno, node.attr))
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Attribute) and node.value.attr == "objects":
            owner = node.value.value
            if isinstance(owner, ast.Name) and owner.id in TENANT_MODELS:
                if node.attr != "for_customer" and node.attr not in WRITES_WITH_AN_EXPLICIT_CUSTOMER:
                    found.append((node.lineno, f"{owner.id}.objects.{node.attr}"))
    return found


def test_the_detector_catches_an_unscoped_read():
    assert offending_calls("x = Chunk.objects.filter(text='a')")
    assert offending_calls("x = Chunk._default_manager.all()")
    assert not offending_calls("x = Chunk.objects.for_customer(c).filter(text='a')")


def test_no_module_reads_tenant_rows_without_for_customer():
    problems = []
    for path in APP.rglob("*.py"):
        if "migrations" in path.parts:
            continue
        problems += [(path.name, line, what) for line, what in offending_calls(path.read_text())]
    assert not problems, problems
