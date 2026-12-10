from tbd_demo.experimental import shout


def test_shout_is_upper_case_greet() -> None:
    assert shout("Ada") == "HELLO, ADA!"
    assert shout() == "HELLO, WORLD!"
