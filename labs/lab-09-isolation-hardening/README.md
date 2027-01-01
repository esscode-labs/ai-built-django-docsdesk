# Lab 9: a secret that is stored as a hash

Lesson 9. Time: up to 8 minutes. Offline; no key, no network.

Start: `python tools/checkout_lesson.py 9 --start`, then `cd work`.

1. Run `python -m pytest -q tests/test_keys.py`. The "hash" is the secret itself, and a blank secret matches a blank hash.
2. In `docsdesk/keys.py`, make `hash_secret` return the SHA-256 hex digest, and `secret_matches` return False for an empty secret or an empty stored hash and otherwise compare the hashes with `hmac.compare_digest`.
3. Run `tests/test_isolation.py` too, then from the playground root: `python -m checks lab-09`.

Files: `docsdesk/keys.py`.
Optional, local-only: ask your agent which test in `tests/test_isolation.py` would fail first if `for_customer` were removed from one view.
