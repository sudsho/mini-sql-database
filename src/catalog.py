"""In-memory catalog of tables and their columns.

Keeps track of what tables exist and their schemas. The executor
calls `get_table()` to know how many columns and which types.
"""


class Schema:
    def __init__(self, name, columns):
        self.name = name
        self.columns = columns  # list of (col_name, sql_type)

    def col_index(self, col_name):
        for i, (n, _) in enumerate(self.columns):
            if n == col_name:
                return i
        raise KeyError("no such column: %s" % col_name)

    def col_type(self, col_name):
        for n, t in self.columns:
            if n == col_name:
                return t
        raise KeyError("no such column: %s" % col_name)

    def col_names(self):
        return [n for (n, _) in self.columns]


class Catalog:
    def __init__(self):
        self._tables = {}

    def create(self, name, columns):
        if name in self._tables:
            raise ValueError("table %s already exists" % name)
        self._tables[name] = Schema(name, columns)
        return self._tables[name]

    def drop(self, name):
        if name not in self._tables:
            raise KeyError("no such table: %s" % name)
        del self._tables[name]

    def get(self, name):
        if name not in self._tables:
            raise KeyError("no such table: %s" % name)
        return self._tables[name]

    def has(self, name):
        return name in self._tables

    def names(self):
        return list(self._tables.keys())
