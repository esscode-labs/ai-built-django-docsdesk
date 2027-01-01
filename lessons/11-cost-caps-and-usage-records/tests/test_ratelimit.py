from django.core.cache import cache

from docsdesk.ratelimit import allow_request, hit


def test_hits_inside_the_limit_pass_and_the_next_one_does_not():
    assert [hit("t", "a", 3, 60) for _ in range(4)] == [True, True, True, False]


def test_buckets_are_separate_per_scope_and_ident():
    assert hit("t", "a", 1, 60) and hit("t", "b", 1, 60) and hit("u", "a", 1, 60)
    assert not hit("t", "a", 1, 60)


def test_one_visitor_is_limited_but_another_visitor_is_not(harbor, settings):
    settings.RATE_PER_CLIENT, settings.RATE_PER_CUSTOMER = 2, 100
    assert allow_request(harbor, "1.1.1.1") and allow_request(harbor, "1.1.1.1")
    assert not allow_request(harbor, "1.1.1.1")
    assert allow_request(harbor, "2.2.2.2")


def test_the_customer_ceiling_holds_even_when_the_address_changes(harbor, settings):
    settings.RATE_PER_CLIENT, settings.RATE_PER_CUSTOMER = 100, 3
    results = [allow_request(harbor, f"10.0.0.{i}") for i in range(5)]
    assert results == [True, True, True, False, False]


def test_the_window_ends_and_the_counter_starts_again(harbor, settings):
    settings.RATE_PER_CLIENT = 1
    assert allow_request(harbor, "1.1.1.1") and not allow_request(harbor, "1.1.1.1")
    cache.clear()  # what the end of the window does
    assert allow_request(harbor, "1.1.1.1")
