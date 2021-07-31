"""Volcano-style executor.

Each operator exposes an `execute(ctx)` generator yielding row tuples.
The top-level `run()` collects results into a list. For now we only
materialize Sort and Limit; the rest stream through.
"""

from . import ast as a
from . import planner as p
from . import expr_eval as ee


class ExecError(Exception):
    pass


class Context:
    """Holds catalog + heap tables + indexes. Passed around the operator tree."""

    def __init__(self, catalog, tables, indexes=None):
        self.catalog = catalog
        self.tables = tables  # dict[name -> HeapTable]
        self.indexes = indexes if indexes is not None else {}  # name -> Index


# --- DDL/DML execute ----------------------------------------------------

def _exec_create(stmt, ctx):
    from . import heap
    schema = ctx.catalog.create(stmt.name, stmt.columns)
    ctx.tables[stmt.name] = heap.HeapTable(schema)
    return [], 0


def _exec_insert(stmt, ctx):
    from . import types as ty
    schema = ctx.catalog.get(stmt.table)
    table = ctx.tables[stmt.table]
    if stmt.columns is None:
        if len(stmt.values) != len(schema.columns):
            raise ExecError(
                "expected %d values, got %d" % (len(schema.columns), len(stmt.values))
            )
        row = []
        for v, (_, t) in zip(stmt.values, schema.columns):
            row.append(ty.coerce(v.value, t))
    else:
        if len(stmt.columns) != len(stmt.values):
            raise ExecError(
                "INSERT column/value count mismatch: %d vs %d"
                % (len(stmt.columns), len(stmt.values))
            )
        row = [None] * len(schema.columns)
        for col_name, lit in zip(stmt.columns, stmt.values):
            idx = schema.col_index(col_name)
            row[idx] = ty.coerce(lit.value, schema.columns[idx][1])
    table.insert(row)
    return [], 1


def _exec_update(stmt, ctx):
    schema = ctx.catalog.get(stmt.table)
    table = ctx.tables[stmt.table]
    n = 0
    for rid, row in list(table.scan()):
        if stmt.where and not ee.predicate_true(stmt.where, row, schema):
            continue
        new_row = list(row)
        for col_ref, expr in stmt.assignments:
            new_row[schema.col_index(col_ref.name)] = ee.eval_expr(expr, row, schema)
        table.update(rid, new_row)
        n += 1
    return [], n


def _exec_create_index(stmt, ctx):
    from .index import Index
    if stmt.name in ctx.indexes:
        raise ExecError("index %s already exists" % stmt.name)
    schema = ctx.catalog.get(stmt.table)
    col_idx = schema.col_index(stmt.column)
    table = ctx.tables[stmt.table]
    idx = Index(stmt.table, stmt.column)
    for rid, row in table.scan():
        if row[col_idx] is not None:
            idx.add(row[col_idx], rid)
    ctx.indexes[stmt.name] = idx
    return [], 0


def _exec_delete(stmt, ctx):
    schema = ctx.catalog.get(stmt.table)
    table = ctx.tables[stmt.table]
    rids = []
    for rid, row in table.scan():
        if stmt.where and not ee.predicate_true(stmt.where, row, schema):
            continue
        rids.append(rid)
    for rid in rids:
        table.delete(rid)
    return [], len(rids)


# --- query plan execute -------------------------------------------------

def _exec_plan(node, ctx):
    if isinstance(node, p.SeqScan):
        schema = ctx.catalog.get(node.table)
        table = ctx.tables[node.table]
        for _, row in table.scan():
            yield schema, row
    elif isinstance(node, p.Filter):
        for schema, row in _exec_plan(node.child, ctx):
            if ee.predicate_true(node.predicate, row, schema):
                yield schema, row
    elif isinstance(node, p.Project):
        for schema, row in _exec_plan(node.child, ctx):
            if node.columns == ["*"]:
                yield schema, row
            else:
                idxs = [schema.col_index(c.name) for c in node.columns]
                yield schema, [row[i] for i in idxs]
    elif isinstance(node, p.Sort):
        rows = list(_exec_plan(node.child, ctx))
        # Stable sort, last key first so first-listed key is the most significant.
        for col_ref, direction in reversed(node.keys):
            reverse = (direction == "DESC")
            rows.sort(
                key=lambda sr: _sort_key(sr[1], sr[0].col_index(col_ref.name)),
                reverse=reverse,
            )
        for schema, row in rows:
            yield schema, row
    elif isinstance(node, p.Limit):
        i = 0
        for schema, row in _exec_plan(node.child, ctx):
            if i >= node.n:
                return
            i += 1
            yield schema, row
    else:
        raise ExecError("unknown plan node: %r" % node)


def _sort_key(row, idx):
    v = row[idx]
    # Put NULLs last
    return (v is None, v)


# --- entrypoint ---------------------------------------------------------

def run(stmt_or_plan, ctx):
    """Run a statement OR a plan. Returns (rows, row_count) where rows is a
    list of (column_names, row) for SELECT, or [] for DML."""
    if isinstance(stmt_or_plan, a.CreateTable):
        return _exec_create(stmt_or_plan, ctx)
    if isinstance(stmt_or_plan, a.Insert):
        return _exec_insert(stmt_or_plan, ctx)
    if isinstance(stmt_or_plan, a.Update):
        return _exec_update(stmt_or_plan, ctx)
    if isinstance(stmt_or_plan, a.Delete):
        return _exec_delete(stmt_or_plan, ctx)
    if isinstance(stmt_or_plan, a.CreateIndex):
        return _exec_create_index(stmt_or_plan, ctx)
    # else: this is a plan tree
    out = []
    for _schema, row in _exec_plan(stmt_or_plan, ctx):
        out.append(row)
    return out, len(out)
