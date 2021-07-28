"""Full scan with a WHERE filter, vs sqlite."""

import sqlite3
import time

from src.database import Database


N = 5000


def bench_mini():
    db = Database()
    db.execute("CREATE TABLE t (id INTEGER, x INTEGER)")
    for i in range(N):
        db.execute("INSERT INTO t VALUES (%d, %d)" % (i, i % 100))
    start = time.perf_counter()
    for _ in range(20):
        db.execute("SELECT id FROM t WHERE x = 7")
    return time.perf_counter() - start


def bench_sqlite():
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE t (id INTEGER, x INTEGER)")
    con.executemany("INSERT INTO t VALUES (?, ?)", [(i, i % 100) for i in range(N)])
    con.commit()
    start = time.perf_counter()
    for _ in range(20):
        con.execute("SELECT id FROM t WHERE x = 7").fetchall()
    elapsed = time.perf_counter() - start
    con.close()
    return elapsed


def main():
    print("scanning %d rows, 20 iters..." % N)
    a = bench_mini()
    b = bench_sqlite()
    print("mini-sql-database: %.3f s" % a)
    print("sqlite3 (memory):  %.3f s" % b)
    print("sqlite is %.1fx faster" % (a / b))


if __name__ == "__main__":
    main()
