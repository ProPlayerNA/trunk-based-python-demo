"""A tiny greeting library that demonstrates trunk-based development for Python packages."""

from importlib.metadata import version

from tbd_demo.greet import greet

__all__ = ["__version__", "greet"]
__version__ = version("tbd-python-demo")
