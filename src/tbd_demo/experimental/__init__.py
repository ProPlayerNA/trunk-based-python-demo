"""Experimental APIs: merged to ``main`` and released, but with **no semver guarantee**.

Anything in this package may change or disappear in any release, including patch releases.
This is how unfinished work ships daily under trunk-based development without committing to
an API. When an API is ready it moves to ``tbd_demo`` in a ``feat:`` PR.
"""

from tbd_demo.experimental._shout import shout

__all__ = ["shout"]
