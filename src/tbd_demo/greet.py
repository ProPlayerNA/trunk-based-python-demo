def greet(name: str | None = None) -> str:
    """Return a greeting for *name*, or for the world when no name is given."""
    return f"Hello, {name}!" if name else "Hello, world!"


def hello(name: str | None = None) -> str:
    """Original 1.0 API, kept for compatibility."""
    return greet(name)
