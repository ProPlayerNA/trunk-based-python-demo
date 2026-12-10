import pytest

import tbd_demo
from tbd_demo.greet import greet, hello


def test_greets_by_name() -> None:
    assert greet("Ada") == "Hello, Ada!"


def test_greets_the_world_without_a_name() -> None:
    assert greet() == "Hello, world!"
    assert greet("") == "Hello, world!"


def test_hello_is_deprecated_but_still_works() -> None:
    with pytest.deprecated_call(match="use greet"):
        assert hello("Ada") == greet("Ada")


def test_version_is_exposed() -> None:
    assert tbd_demo.__version__
