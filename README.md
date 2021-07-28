# mini-sql-database

A tiny SQL database written from scratch in Python. Lexer, parser, planner, executor, B-tree index, the works.

This is mostly a learning project. The goal is to understand what actually happens between typing `SELECT * FROM t WHERE x > 5` and getting rows back.

## Goals

- Hand-written lexer (pure python, no `ply` runtime dependency)
- Recursive descent parser producing an AST
- Logical and physical query plans
- Volcano-style executor with operators (Scan, Filter, Project, Sort, Limit)
- B-tree index on disk (split / merge / search from scratch)
- Tiny REPL `mysqldb>` for ad-hoc queries
- Benchmarks against sqlite for sanity checks

## Supported SQL subset

- `CREATE TABLE t (col TYPE, ...)`
- `CREATE INDEX name ON t (col)`
- `INSERT INTO t [(cols)] VALUES (...)`
- `SELECT col, ... FROM t [WHERE expr] [ORDER BY col [ASC|DESC]] [LIMIT n]`
- `UPDATE t SET col = expr [, ...] [WHERE expr]`
- `DELETE FROM t [WHERE expr]`

Types: `INTEGER`, `TEXT`, `NULL`. Operators: `+ - * /`, `= <> < <= > >=`, `AND OR`.

Three-valued logic on NULL in `WHERE`: NULL is treated as false.

## Architecture

```
   SQL text
      |
      v
  +---------+        +----------+        +-----------+        +-----------+
  | Lexer   | -----> | Parser   | -----> | Planner   | -----> | Executor  |
  | (toks)  |        | (AST)    |        | (op tree) |        | (rows)    |
  +---------+        +----------+        +-----------+        +-----+-----+
                                                                    |
                                            +-----------+-----------+-----------+
                                            v           v           v           v
                                        Catalog     HeapTable     Index       Pager
                                        (schemas)   (rows)        (BTree)     (pages)
```

Module map:

| File | What it does |
|---|---|
| `src/lexer.py`      | Tokenizes SQL text into a stream of `Token`. |
| `src/parser.py`     | Recursive descent parser producing AST nodes. |
| `src/ast.py`        | Plain-data AST node classes. |
| `src/planner.py`    | Builds operator trees (`SeqScan`, `Filter`, `Project`, `Sort`, `Limit`, `IndexScan`). |
| `src/executor.py`   | Walks operator trees volcano-style; runs DML directly. |
| `src/expr_eval.py`  | Evaluates expressions over a row, with NULL semantics. |
| `src/catalog.py`    | Tracks tables and their schemas. |
| `src/heap.py`       | Tiny in-memory heap of rows for each table. |
| `src/btree.py`      | A B-tree from scratch (search / insert / delete / range scan). |
| `src/index.py`      | Wraps a `BTree` as a column index. |
| `src/storage.py`    | File-backed `Pager` and an LRU `PageCache`. |
| `src/row.py`        | Row encode / decode for on-disk format. |
| `src/database.py`   | Top-level `Database` wrapper used by REPL/tests. |
| `src/cli.py`        | The `mysqldb>` REPL. |

## Install / run

```
pip install -r requirements.txt
python -m src                          # REPL
python -m src examples/users.sql       # run a script
```

Example:

```
mysqldb> CREATE TABLE users (id INTEGER, name TEXT, age INTEGER);
ok (0 rows affected)
mysqldb> INSERT INTO users VALUES (1, 'alice', 30);
ok (1 rows affected)
mysqldb> INSERT INTO users VALUES (2, 'bob', 25);
ok (1 rows affected)
mysqldb> SELECT name FROM users WHERE age > 25 ORDER BY age DESC;
+-------+
| name  |
+-------+
| alice |
+-------+
(1 row)
```

## Tests

```
pytest -q
```

100+ tests covering the lexer, parser, expression evaluator, B-tree, page cache,
catalog, planner, executor, and end-to-end SQL flows.

## Benchmarks (vs sqlite3)

Tiny dataset benchmarks under `benchmarks/`:

| Workload                | mini-sql-database | sqlite3 (`:memory:`) | ratio |
|-------------------------|-------------------|----------------------|-------|
| Insert 5 000 rows       | ~1.2 s            | ~0.02 s              | ~60x  |
| 20 full scans (5 000)   | ~0.9 s            | ~0.03 s              | ~30x  |

Numbers will vary by machine. Sqlite3 is C and very mature, this project is
pure-python with no batching or compiled query plan, so the gap is expected.

```
python -m benchmarks.bench_inserts
python -m benchmarks.bench_scan
python -m benchmarks.bench_index_lookup
```

## CI

`ci/test.yml.example` is a GitHub Actions workflow you can copy to
`.github/workflows/test.yml`. It runs `pytest` on Python 3.8 and 3.9.

## Status

Single-file in-memory tables are fully working. Persistence via the pager is wired up
but the heap doesn't yet round-trip to disk; that's a TODO.
