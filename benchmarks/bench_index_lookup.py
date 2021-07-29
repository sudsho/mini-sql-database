"""Index point-lookup vs full scan vs sqlite3 with primary key."""

import sqlite3
import time

from src.btree import BTree


N = 50000
LOOKUPS = 1000


def bench_btree():
    t = BTree(t=8)
    for i in range(N):
        t.insert(i, "row%d" % i)
    start = time.perf_counter()
    for k in range(LOOKUPS):
        assert t.search(k * 7 % N) is not None
    return time.perf_counter() - start


def bench_python_dict():
    d = {i: "row%d" % i for i in range(N)}
    start = time.perf_counter()
    for k in range(LOOKUPS):
        assert d[k * 7 % N] is not None
    return time.perf_counter() - start


def bench_sqlite():
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, name TEXT)")
    con.executemany("INSERT INTO t VALUES (?, ?)", [(i, "row%d" % i) for i in range(N)])
    con.commit()
    start = time.perf_counter()
    for k in range(LOOKUPS):
        con.execute("SELECT name FROM t WHERE id = ?", (k * 7 % N,)).fetchone()
    elapsed = time.perf_counter() - start
    con.close()
    return elapsed


def main():
    print("looking up %d random keys in %d-row table..." % (LOOKUPS, N))
    a = bench_btree()
    b = bench_python_dict()
    c = bench_sqlite()
    print("our btree:        %.3f s" % a)
    print("python dict:      %.3f s  (perfect hash, no point of comparison)" % b)
    print("sqlite3 (PK idx): %.3f s" % c)


if __name__ == "__main__":
    main()
