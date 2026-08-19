"""Offline smoke test for mini-sql-database.

Runs the whole engine (lexer -> parser -> planner -> executor -> heap/B-tree
index) end to end with no external dependencies, no network, no files on disk.
Pure standard-library Python.

It exercises:
  - CREATE TABLE + INSERT
  - SELECT with WHERE, ORDER BY, LIMIT
  - UPDATE
  - DELETE
  - CREATE INDEX and an indexed B-tree lookup
and asserts the query results are exactly what we expect.

Finally it replays one of the bundled example .sql scripts through the same
executor the REPL uses, to prove the script path works too.

Run it with:

    python scripts/smoke.py

Exit code 0 means every assertion passed.
"""

import io
import os
import sys
from contextlib import redirect_stdout

# Make `src` importable when run from the repo root or from anywhere.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.database import Database
from src.cli import _run_script


def check(label, got, want):
    if got != want:
        raise AssertionError("%s: expected %r, got %r" % (label, want, got))
    print("  ok  %-38s -> %r" % (label, got))


def smoke_core():
    print("[1] CREATE TABLE + INSERT")
    db = Database()
    db.execute("CREATE TABLE users (id INTEGER, name TEXT, age INTEGER)")
    people = [
        (1, "alice", 30),
        (2, "bob", 25),
        (3, "carol", 40),
        (4, "dave", 35),
        (5, "erin", 28),
    ]
    for pid, name, age in people:
        _, n = db.execute("INSERT INTO users VALUES (%d, '%s', %d)" % (pid, name, age))
        assert n == 1, "insert should affect 1 row"
    cols, rows = db.execute("SELECT * FROM users")
    check("row count after inserts", len(rows), 5)
    check("column names", cols, ["id", "name", "age"])

    print("[2] SELECT with WHERE + ORDER BY + LIMIT")
    _, rows = db.execute(
        "SELECT name FROM users WHERE age > 27 ORDER BY age DESC LIMIT 2"
    )
    check("top-2 oldest over 27", [r[0] for r in rows], ["carol", "dave"])

    _, rows = db.execute("SELECT name, age FROM users WHERE age >= 28 AND age <= 35")
    check(
        "range 28..35 (asc by insert order)",
        sorted(r[0] for r in rows),
        ["alice", "dave", "erin"],
    )

    print("[3] UPDATE")
    _, n = db.execute("UPDATE users SET age = age + 1 WHERE name = 'alice'")
    check("rows updated", n, 1)
    _, rows = db.execute("SELECT age FROM users WHERE name = 'alice'")
    check("alice aged by one", rows, [[31]])

    print("[4] DELETE")
    _, n = db.execute("DELETE FROM users WHERE age > 35")
    check("rows deleted (age > 35)", n, 1)  # only carol (40)
    _, rows = db.execute("SELECT name FROM users")
    check("survivors", sorted(r[0] for r in rows), ["alice", "bob", "dave", "erin"])

    print("[5] CREATE INDEX + indexed B-tree lookup")
    db.execute("CREATE INDEX users_id_idx ON users (id)")
    assert "users_id_idx" in db.indexes, "index should be registered"
    idx = db.indexes["users_id_idx"]

    # Resolve the row id the index points at back to a concrete row.
    rid_by_row = {rid: row for rid, row in db.tables["users"].scan()}
    rid = idx.lookup(4)  # dave
    check("index lookup id=4 returns a rid", rid is not None, True)
    check("indexed row for id=4", rid_by_row[rid], [4, "dave", 35])
    check("index lookup id=2 -> bob", rid_by_row[idx.lookup(2)][1], "bob")
    check("index miss for absent key", idx.lookup(999), None)


def smoke_example_script():
    print("[6] Replay bundled example script through the REPL executor")
    script = os.path.join(ROOT, "examples", "employees.sql")
    db = Database()
    buf = io.StringIO()
    with redirect_stdout(buf):
        _run_script(db, script)
    out = buf.getvalue()

    # The employees.sql script builds an index and runs several SELECTs.
    assert "error" not in out.lower(), "example script printed an error:\n" + out
    assert "emp_dept_idx" in db.indexes, "example script did not build its index"
    # Sanity check one query the script prints: eng salaries, highest first.
    _, rows = db.execute(
        "SELECT name FROM employees WHERE dept = 'eng' ORDER BY salary DESC"
    )
    check("eng by salary desc", [r[0] for r in rows], ["frank", "bob", "alice"])
    print("  ok  example script ran, printed %d lines" % len(out.splitlines()))


def main():
    print("mini-sql-database offline smoke")
    print("=" * 50)
    smoke_core()
    smoke_example_script()
    print("=" * 50)
    print("SMOKE OK: all assertions passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
