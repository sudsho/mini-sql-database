"""Evaluate AST expressions against a single row.

Helper for Filter and ORDER BY. Tries to behave like SQL:
  - NULL is falsy in WHERE
  - comparing NULL to anything is NULL (not True, not False)
"""

from . import ast as a


_CMP = {
    "=":  lambda x, y: x == y,
    "<>": lambda x, y: x != y,
    "<":  lambda x, y: x <  y,
    "<=": lambda x, y: x <= y,
    ">":  lambda x, y: x >  y,
    ">=": lambda x, y: x >= y,
}


def _arith_add(x, y):
    return x + y


def _arith_sub(x, y):
    return x - y


def _arith_mul(x, y):
    return x * y


def _arith_div(x, y):
    if y == 0:
        return None  # SQL behaviour: divide by zero -> NULL
    return x // y if isinstance(x, int) and isinstance(y, int) else x / y


_ARITH = {"+": _arith_add, "-": _arith_sub, "*": _arith_mul, "/": _arith_div}


def eval_expr(expr, row, schema):
    """Evaluate an expression against (row, schema). Returns python value or None."""
    if isinstance(expr, a.Literal):
        return expr.value
    if isinstance(expr, a.Column):
        idx = schema.col_index(expr.name)
        return row[idx]
    if isinstance(expr, a.BinaryOp):
        if expr.op == "AND":
            l = eval_expr(expr.left, row, schema)
            if not l:
                return False
            return bool(eval_expr(expr.right, row, schema))
        if expr.op == "OR":
            l = eval_expr(expr.left, row, schema)
            if l:
                return True
            return bool(eval_expr(expr.right, row, schema))
        l = eval_expr(expr.left, row, schema)
        r = eval_expr(expr.right, row, schema)
        if l is None or r is None:
            return None  # SQL three-valued logic
        if expr.op in _CMP:
            return _CMP[expr.op](l, r)
        if expr.op in _ARITH:
            return _ARITH[expr.op](l, r)
        raise ValueError("unsupported operator: %s" % expr.op)
    raise TypeError("can't evaluate %r" % expr)


def predicate_true(expr, row, schema):
    """Like eval_expr but treats NULL as false (WHERE semantics)."""
    v = eval_expr(expr, row, schema)
    if v is None:
        return False
    return bool(v)
