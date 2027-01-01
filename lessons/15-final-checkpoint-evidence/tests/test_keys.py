"""Public key versus secret key: the secret is stored as a hash and a blank value never matches."""

from docsdesk.keys import hash_secret, new_secret, secret_matches


def test_a_secret_is_long_random_and_prefixed():
    first, second = new_secret(), new_secret()
    assert first != second and first.startswith("dds_") and len(first) >= 30


def test_the_stored_value_is_a_hash_and_not_the_secret():
    secret = new_secret()
    stored = hash_secret(secret)
    assert stored != secret and secret not in stored and len(stored) == 64


def test_the_right_secret_matches_and_a_wrong_one_does_not():
    secret = new_secret()
    stored = hash_secret(secret)
    assert secret_matches(secret, stored)
    assert not secret_matches(secret + "x", stored) and not secret_matches("dds_other", stored)


def test_a_blank_secret_and_a_blank_stored_hash_never_match():
    assert not secret_matches("", "")
    assert not secret_matches("", hash_secret("anything"))
    assert not secret_matches("anything", "")
