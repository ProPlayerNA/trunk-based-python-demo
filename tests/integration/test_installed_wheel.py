"""Run against the *built wheel* installed in a clean environment, not the source tree.

Catches packaging mistakes (missing modules, py.typed, entry points) that unit tests can't.
"""

import subprocess
import sys
from importlib.metadata import version
from importlib.resources import files

import tbd_demo


def test_imported_from_site_packages_not_src() -> None:
    assert "site-packages" in (tbd_demo.__file__ or "")


def test_version_matches_distribution_metadata() -> None:
    assert tbd_demo.__version__ == version("tbd-python-demo")


def test_ships_type_information() -> None:
    assert files("tbd_demo").joinpath("py.typed").is_file()


def test_module_entry_point() -> None:
    out = subprocess.run(
        [sys.executable, "-m", "tbd_demo", "Ada"], capture_output=True, text=True, check=True
    )
    assert out.stdout == "Hello, Ada!\n"
