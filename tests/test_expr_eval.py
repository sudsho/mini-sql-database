from src import ast as a
from src import types as ty
from src.catalog import Schema
from src.expr_eval import eval_expr, predicate_true


def schema_xy():
    return Schema("t", [("x", ty.INTEGER), ("y", ty.TEXT)])


def test_literal_int():
    assert eval_expr(a.Literal(5, ty.INTEGER), [None, None], schema_xy()) == 5


def test_column_lookup():
    assert eval_expr(a.Column(name="x"), [42, "z"], schema_xy()) == 42


def test_eq_true():
    e = a.BinaryOp("=", a.Column(name="x"), a.Literal(5, ty.INTEGER))
    assert eval_expr(e, [5, None], schema_xy()) is True


def test_lt_true():
    e = a.BinaryOp("<", a.Column(name="x"), a.Literal(10, ty.INTEGER))
    assert eval_expr(e, [3, None], schema_xy()) is True


def test_null_returns_null():
    e = a.BinaryOp("=", a.Column(name="x"), a.Literal(5, ty.INTEGER))
    assert eval_expr(e, [None, None], schema_xy()) is None


def test_predicate_true_treats_null_as_false():
    e = a.BinaryOp("=", a.Column(name="x"), a.Literal(5, ty.INTEGER))
    assert predicate_true(e, [None, None], schema_xy()) is False


def test_and_short_circuits():
    e = a.BinaryOp(
        "AND",
        a.Literal(False, ty.INTEGER),
        a.BinaryOp("/", a.Literal(1, ty.INTEGER), a.Literal(0, ty.INTEGER)),
    )
    # The right side would be NULL (div by zero) but AND short-circuits.
    assert eval_expr(e, [None, None], schema_xy()) is False


def test_arith_add():
    e = a.BinaryOp("+", a.Column(name="x"), a.Literal(2, ty.INTEGER))
    assert eval_expr(e, [3, None], schema_xy()) == 5


def test_arith_div_by_zero_is_null():
    e = a.BinaryOp("/", a.Column(name="x"), a.Literal(0, ty.INTEGER))
    assert eval_expr(e, [10, None], schema_xy()) is None
