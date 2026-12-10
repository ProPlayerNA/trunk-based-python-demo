from tbd_demo.greet import greet


def shout(name: str | None = None) -> str:
    """Like :func:`tbd_demo.greet`, but louder. Experimental: the signature may change."""
    return greet(name).upper()
