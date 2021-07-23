import pytest

from src import types as ty


def test_python_type_int():
    assert ty.python_type(ty.INTEGER) is int


def test_python_type_text():
    assert ty.python_type(ty.TEXT) is str


def test_python_type_unknown_raises():
    with pytest.raises(ValueError):
        ty.python_type("FLOAT")


def test_coerce_none():
    assert ty.coerce(None, ty.INTEGER) is None
    assert ty.coerce(None, ty.TEXT) is None


def test_coerce_int_from_int():
    assert ty.coerce(5, ty.INTEGER) == 5


def test_coerce_int_from_str():
    assert ty.coerce("42", ty.INTEGER) == 42


def test_coerce_int_from_bool():
    assert ty.coerce(True, ty.INTEGER) == 1
    assert ty.coerce(False, ty.INTEGER) == 0


def test_coerce_text_from_int():
    assert ty.coerce(5, ty.TEXT) == "5"


def test_is_null():
    assert ty.is_null(None)
    assert not ty.is_null(0)
    assert not ty.is_null("")
