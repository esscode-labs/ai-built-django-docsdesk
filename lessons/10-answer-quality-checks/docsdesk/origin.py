"""Which web pages may talk to a customer's widget endpoint. The list belongs to the customer; the server checks it."""


def normalize_origin(origin: str) -> str:
    """An origin is scheme, host and port with no path. Compare lower-case and without a trailing slash."""
    return (origin or "").strip().lower().rstrip("/")


def origin_allowed(customer, origin: str) -> bool:
    """True only when the origin is on this customer's list. An empty list allows nothing."""
    wanted = normalize_origin(origin)
    allowed = {normalize_origin(o) for o in customer.allowed_origins}
    return bool(wanted) and wanted in allowed
