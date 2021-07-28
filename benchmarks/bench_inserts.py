"""Insert throughput vs sqlite3.

Inserts N rows into a tiny table with both engines and prints elapsed
seconds. The numbers are unfair to mini-sql-database (interpreted python,
no batched inserts) but they're a sanity check.
"""

import sqlite3
import time

from src.database import Database


N = 5000


def bench_mini():
    db = Database()
    db.execute("CREATE TABLE t (id INTEGER, name TEXT)")
    start = time.perf_counter()
    for i in range(N):
        db.execute("INSERT INTO t VALUES (%d, 'name%d')" % (i, i))
    return time.perf_counter() - start


def bench_sqlite():
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE t (id INTEGER, name TEXT)")
    start = time.perf_counter()
    for i in range(N):
        con.execute("INSERT INTO t VALUES (?, ?)", (i, "name%d" % i))
    con.commit()
    elapsed = time.perf_counter() - start
    con.close()
    return elapsed


def main():
    print("inserting %d rows..." % N)
    a = bench_mini()
    b = bench_sqlite()
    print("mini-sql-database: %.3f s  (%.0f rows/s)" % (a, N / a))
    print("sqlite3 (memory):  %.3f s  (%.0f rows/s)" % (b, N / b))
    print("sqlite is %.1fx faster" % (a / b))


if __name__ == "__main__":
    main()
