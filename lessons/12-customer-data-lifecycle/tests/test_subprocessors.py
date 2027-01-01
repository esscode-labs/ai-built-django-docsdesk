"""D10, part four: the subprocessor list is generated from data and checked against the inventory."""

from docsdesk.privacy import vendors_in_use
from docsdesk.subprocessors import load, problems, render

GOOD = {
    "name": "Vendor A",
    "purpose": "Hosting",
    "data": ["rows"],
    "region": "UNVERIFIED",
    "dpa": "signed",
    "trains_on_data": "no",
}


def test_the_shipped_list_covers_every_vendor_the_inventory_names():
    names = {item["name"] for item in load()}
    assert vendors_in_use() == names


def test_a_vendor_that_receives_data_but_is_not_listed_is_an_open_question():
    found = problems([GOOD], in_use={"Vendor A", "Vendor B"})
    assert any("Vendor B" in line and "not on the list" in line for line in found)


def test_a_listed_vendor_that_nothing_uses_is_flagged_as_stale():
    found = problems([GOOD, dict(GOOD, name="Vendor C")], in_use={"Vendor A"})
    assert any("Vendor C" in line and "no inventory item" in line for line in found)


def test_missing_agreement_or_unknown_training_use_is_flagged():
    found = problems([dict(GOOD, dpa="requested", trains_on_data="unknown")], in_use={"Vendor A"})
    assert any("no signed data processing agreement" in line for line in found)
    assert any("may keep or train" in line for line in found)


def test_a_clean_list_has_no_open_questions():
    assert problems([GOOD], in_use={"Vendor A"}) == []


def test_the_shipped_list_keeps_its_two_honest_open_questions():
    found = problems(load())
    assert len(found) == 2 and all("Example Model Co" in line for line in found)


def test_the_table_is_sorted_and_repeatable():
    items = [dict(GOOD, name="Zed"), dict(GOOD, name="Alpha")]
    table = render(items)
    assert table == render(list(reversed(items))) and table.index("Alpha") < table.index("Zed")
