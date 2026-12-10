from typing_extensions import deprecated


def greet(name: str | None = None) -> str:
    """Return a greeting for *name*, or for the world when no name is given."""
    return f"Hello, {name}!" if name else "Hello, world!"


@deprecated("hello() is deprecated since 1.1 and will be removed in 2.0; use greet() instead.")
def hello(name: str | None = None) -> str:
    """Deprecated alias of :func:`greet`, kept until 2.0."""
    return greet(name)
