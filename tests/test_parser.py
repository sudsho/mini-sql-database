import pytest

from src.parser import parse, ParseError
from src import ast as a
from src import types as ty


def test_create_table_simple():
    s = parse("CREATE TABLE t (id INTEGER, name TEXT)")
    assert isinstance(s, a.CreateTable)
    assert s.name == "t"
    assert s.columns == [("id", ty.INTEGER), ("name", ty.TEXT)]


def test_create_table_trailing_semi():
    s = parse("CREATE TABLE t (id INTEGER);")
    assert s.name == "t"


def test_insert_no_columns():
    s = parse("INSERT INTO t VALUES (1, 'a')")
    assert isinstance(s, a.Insert)
    assert s.table == "t"
    assert s.columns is None
    assert [v.value for v in s.values] == [1, "a"]


def test_insert_with_columns():
    s = parse("INSERT INTO t (id, name) VALUES (5, 'x')")
    assert s.columns == ["id", "name"]


def test_select_star():
    s = parse("SELECT * FROM t")
    assert s.columns == ["*"]
    assert s.table == "t"


def test_select_columns():
    s = parse("SELECT a, b, c FROM t")
    assert [c.name for c in s.columns] == ["a", "b", "c"]


def test_select_where_simple():
    s = parse("SELECT * FROM t WHERE id = 1")
    assert isinstance(s.where, a.BinaryOp)
    assert s.where.op == "="


def test_select_where_and_or():
    s = parse("SELECT * FROM t WHERE a = 1 AND b > 2 OR c < 3")
    # OR sits at the top of the tree
    assert s.where.op == "OR"
    assert s.where.left.op == "AND"


def test_select_order_by():
    s = parse("SELECT * FROM t ORDER BY a, b DESC")
    assert s.order_by[0][0].name == "a"
    assert s.order_by[0][1] == "ASC"
    assert s.order_by[1][1] == "DESC"


def test_select_limit():
    s = parse("SELECT * FROM t LIMIT 10")
    assert s.limit == 10


def test_select_full():
    s = parse("SELECT a, b FROM t WHERE c = 1 ORDER BY a DESC LIMIT 5")
    assert s.limit == 5
    assert s.where.op == "="
    assert s.order_by[0][1] == "DESC"


def test_update():
    s = parse("UPDATE t SET a = 1, b = 2 WHERE c = 3")
    assert isinstance(s, a.Update)
    assert s.table == "t"
    assert len(s.assignments) == 2
    assert s.where.op == "="


def test_delete():
    s = parse("DELETE FROM t WHERE x > 5")
    assert isinstance(s, a.Delete)
    assert s.table == "t"


def test_create_index():
    s = parse("CREATE INDEX foo ON t (x)")
    assert isinstance(s, a.CreateIndex)
    assert s.name == "foo"
    assert s.column == "x"


def test_unterminated_statement():
    with pytest.raises(ParseError):
        parse("SELECT FROM")
