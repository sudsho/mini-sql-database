"""Top-level Database object.

Wires together: parser -> planner -> executor on top of a Catalog plus
an in-memory dict of HeapTables. The CLI / tests use this.
"""

from . import parser as parser_mod
from . import planner as planner_mod
from . import executor as exec_mod
from .catalog import Catalog


class Database:
    def __init__(self):
        self.catalog = Catalog()
        self.tables = {}
        self.indexes = {}

    def execute(self, sql):
        """Run a single SQL statement. Returns (column_names, rows)
        for SELECT or (None, row_count) for DML/DDL."""
        stmt = parser_mod.parse(sql)
        plan = planner_mod.plan(stmt)
        ctx = exec_mod.Context(self.catalog, self.tables, self.indexes)
        # SELECTs come back as a plan tree; DDL/DML come back as the AST node.
        result, n = exec_mod.run(plan, ctx)
        from . import ast as a
        if isinstance(stmt, a.Select):
            cols = self._select_columns(stmt)
            return cols, result
        return None, n

    # --- helpers --------------------------------------------------------
    def _select_columns(self, stmt):
        if stmt.columns == ["*"]:
            schema = self.catalog.get(stmt.table)
            return schema.col_names()
        return [c.name for c in stmt.columns]
