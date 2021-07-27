"""Tiny in-memory heap of rows per table.

For now a table is just a python list of row tuples. We'll add a real
disk-backed heap later (slotted page layout). The interface stays the same
so the executor doesn't care.
"""


class HeapTable:
    def __init__(self, schema):
        self.schema = schema
        self._rows = []
        self._next_id = 1

    def insert(self, row):
        rid = self._next_id
        self._next_id += 1
        self._rows.append((rid, list(row)))
        return rid

    def scan(self):
        # Snapshot so callers can mutate the heap during iteration.
        # (UPDATE / DELETE both rely on this.)
        for rid, row in list(self._rows):
            yield rid, row

    def update(self, rid, new_row):
        for i, (existing_rid, _) in enumerate(self._rows):
            if existing_rid == rid:
                self._rows[i] = (rid, list(new_row))
                return True
        return False

    def delete(self, rid):
        for i, (existing_rid, _) in enumerate(self._rows):
            if existing_rid == rid:
                del self._rows[i]
                return True
        return False

    def count(self):
        return len(self._rows)
