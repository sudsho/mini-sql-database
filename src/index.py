"""Index abstraction.

For now an Index wraps a BTree, mapping `column value -> row id`. The
executor doesn't use this yet; the planner has to learn to pick it up
in a later pass (see TODOs in planner.py).
"""

from .btree import BTree


class Index:
    def __init__(self, table_name, column_name, t=4):
        self.table = table_name
        self.column = column_name
        self._tree = BTree(t=t)

    def add(self, key, rid):
        self._tree.insert(key, rid)

    def remove(self, key):
        self._tree.delete(key)

    def lookup(self, key):
        return self._tree.search(key)

    def range(self, lo=None, hi=None):
        for k, v in self._tree.range_scan(lo, hi):
            yield k, v
