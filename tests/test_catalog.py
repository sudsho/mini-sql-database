import pytest

from src import types as ty
from src.catalog import Catalog, Schema


def test_create_and_get():
    c = Catalog()
    c.create("t", [("a", ty.INTEGER), ("b", ty.TEXT)])
    s = c.get("t")
    assert s.name == "t"
    assert s.col_names() == ["a", "b"]


def test_create_duplicate_raises():
    c = Catalog()
    c.create("t", [("a", ty.INTEGER)])
    with pytest.raises(ValueError):
        c.create("t", [("a", ty.INTEGER)])


def test_get_missing_raises():
    c = Catalog()
    with pytest.raises(KeyError):
        c.get("missing")


def test_drop():
    c = Catalog()
    c.create("t", [("a", ty.INTEGER)])
    c.drop("t")
    assert not c.has("t")


def test_drop_missing_raises():
    c = Catalog()
    with pytest.raises(KeyError):
        c.drop("nope")


def test_col_index_lookup():
    s = Schema("t", [("a", ty.INTEGER), ("b", ty.TEXT), ("c", ty.INTEGER)])
    assert s.col_index("b") == 1
    with pytest.raises(KeyError):
        s.col_index("z")


def test_col_type():
    s = Schema("t", [("a", ty.INTEGER), ("b", ty.TEXT)])
    assert s.col_type("a") == ty.INTEGER
    assert s.col_type("b") == ty.TEXT
