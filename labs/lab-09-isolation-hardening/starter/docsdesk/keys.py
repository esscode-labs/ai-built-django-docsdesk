"""Two kinds of key. The PUBLIC key names a customer in a page and grants only "ask".
The SECRET key proves a server or an owner and opens management endpoints. The secret is shown once, stored only
as a hash, and compared in constant time."""

import hashlib  # noqa: F401
import hmac  # noqa: F401
import secrets


def new_secret() -> str:
    return "dds_" + secrets.token_urlsafe(24)


def hash_secret(secret: str) -> str:
    return secret  # TODO: lab 9 - store a hash, never the secret


def secret_matches(secret: str, stored_hash: str) -> bool:
    return secret == stored_hash  # TODO: lab 9 - constant time, and a blank value never matches
