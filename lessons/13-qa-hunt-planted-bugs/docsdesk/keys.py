"""Two kinds of key. The PUBLIC key names a customer in a page and grants only "ask".
The SECRET key proves a server or an owner and opens management endpoints. The secret is shown once, stored only
as a hash, and compared in constant time."""

import hashlib
import hmac
import secrets


def new_secret() -> str:
    return "dds_" + secrets.token_urlsafe(24)


def hash_secret(secret: str) -> str:
    return hashlib.sha256(secret.encode()).hexdigest()


def secret_matches(secret: str, stored_hash: str) -> bool:
    """False for an empty secret or an empty stored hash: a customer with no secret must never match a blank header."""
    if not secret or not stored_hash:
        return False
    return hmac.compare_digest(hash_secret(secret), stored_hash)
