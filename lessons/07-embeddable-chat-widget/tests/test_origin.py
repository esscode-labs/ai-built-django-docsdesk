"""D8, part one: a page may use the widget only when its origin is on the customer's list."""

from docsdesk.models import Customer
from docsdesk.origin import normalize_origin, origin_allowed


def customer(*origins):
    return Customer(name="Harbor Cafe", allowed_origins=list(origins))


def test_an_origin_on_the_list_is_allowed():
    assert origin_allowed(customer("https://harbor.example"), "https://harbor.example")


def test_an_origin_that_is_not_on_the_list_is_refused():
    assert not origin_allowed(customer("https://harbor.example"), "https://evil.example")


def test_an_empty_list_allows_nothing_and_so_does_an_empty_origin():
    assert not origin_allowed(customer(), "https://harbor.example")
    assert not origin_allowed(customer("https://harbor.example"), "")


def test_scheme_and_port_are_part_of_the_origin():
    c = customer("https://harbor.example")
    assert not origin_allowed(c, "http://harbor.example")
    assert not origin_allowed(c, "https://harbor.example:8443")


def test_a_look_alike_host_and_the_null_origin_are_refused():
    c = customer("https://harbor.example")
    assert not origin_allowed(c, "https://harbor.example.evil.example")
    assert not origin_allowed(c, "null")


def test_case_and_a_trailing_slash_do_not_matter():
    assert normalize_origin(" HTTPS://Harbor.Example/ ") == "https://harbor.example"
    assert origin_allowed(customer("https://harbor.example"), "HTTPS://HARBOR.EXAMPLE/")
