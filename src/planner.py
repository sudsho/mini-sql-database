"""Logical query planner.

Turns AST statements into operator trees. Operators are simple
pythonic objects the executor can step through volcano-style.

For now we don't do any optimization (no predicate pushdown, no
index selection). That comes later. Just produce a correct plan.
"""

from . import ast as a


# ---- logical / physical operator nodes -------------------------------------

class SeqScan:
    def __init__(self, table):
        self.table = table

    def __repr__(self):
        return "SeqScan(%s)" % self.table


class Filter:
    def __init__(self, child, predicate):
        self.child = child
        self.predicate = predicate

    def __repr__(self):
        return "Filter(%r, %r)" % (self.predicate, self.child)


class Project:
    def __init__(self, child, columns):
        self.child = child
        self.columns = columns

    def __repr__(self):
        return "Project(%r, %r)" % (self.columns, self.child)


class Sort:
    def __init__(self, child, keys):
        self.child = child
        self.keys = keys  # list of (Column, "ASC"|"DESC")

    def __repr__(self):
        return "Sort(%r, %r)" % (self.keys, self.child)


class Limit:
    def __init__(self, child, n):
        self.child = child
        self.n = n

    def __repr__(self):
        return "Limit(%d, %r)" % (self.n, self.child)


# ---- planner front-door ----------------------------------------------------

def plan(stmt):
    """Build a plan tree for the given AST statement."""
    if isinstance(stmt, a.Select):
        return _plan_select(stmt)
    # CREATE/INSERT/UPDATE/DELETE are passed straight through to the executor
    # for now, no plan tree needed.
    return stmt


def _plan_select(sel):
    op = SeqScan(sel.table)
    if sel.where is not None:
        op = Filter(op, sel.where)
    # Sort BEFORE Project so ORDER BY can name columns that aren't projected
    # out. (Otherwise SELECT name FROM users ORDER BY age fails.)
    if sel.order_by:
        op = Sort(op, sel.order_by)
    op = Project(op, sel.columns)
    if sel.limit is not None:
        op = Limit(op, sel.limit)
    return op
