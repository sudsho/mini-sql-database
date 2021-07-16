"""AST node definitions.

These are the things the parser spits out. Trying to keep them as plain dataclass-y
holders so the planner can pattern-match on them without too much fuss.
"""


class Node:
    pass


# ---- expressions -----------------------------------------------------------

class Literal(Node):
    def __init__(self, value, sql_type):
        self.value = value
        self.sql_type = sql_type

    def __repr__(self):
        return "Literal(%r, %s)" % (self.value, self.sql_type)


class Column(Node):
    def __init__(self, name, table=None):
        self.name = name
        self.table = table

    def __repr__(self):
        if self.table:
            return "Column(%s.%s)" % (self.table, self.name)
        return "Column(%s)" % self.name


class BinaryOp(Node):
    def __init__(self, op, left, right):
        self.op = op
        self.left = left
        self.right = right

    def __repr__(self):
        return "BinaryOp(%s, %r, %r)" % (self.op, self.left, self.right)


# ---- statements ------------------------------------------------------------

class CreateTable(Node):
    def __init__(self, name, columns):
        # columns: list of (name, sql_type)
        self.name = name
        self.columns = columns

    def __repr__(self):
        return "CreateTable(%s, %r)" % (self.name, self.columns)


class Insert(Node):
    def __init__(self, table, columns, values):
        self.table = table
        self.columns = columns  # list[str] or None
        self.values = values    # list[Literal]

    def __repr__(self):
        return "Insert(%s, %r, %r)" % (self.table, self.columns, self.values)


class Select(Node):
    def __init__(self, columns, table, where=None, order_by=None, limit=None):
        self.columns = columns      # list of Column or "*"
        self.table = table
        self.where = where
        self.order_by = order_by    # list of (Column, "ASC"|"DESC")
        self.limit = limit

    def __repr__(self):
        return "Select(%r, %s, where=%r, order=%r, limit=%r)" % (
            self.columns, self.table, self.where, self.order_by, self.limit
        )


class Update(Node):
    def __init__(self, table, assignments, where=None):
        self.table = table
        self.assignments = assignments   # list of (Column, expr)
        self.where = where


class Delete(Node):
    def __init__(self, table, where=None):
        self.table = table
        self.where = where


class CreateIndex(Node):
    def __init__(self, name, table, column):
        self.name = name
        self.table = table
        self.column = column
