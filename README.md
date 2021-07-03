# mini-sql-database

A tiny SQL database written from scratch in Python. Lexer, parser, planner, executor, B-tree index, the works.

This is mostly a learning project. The goal is to understand what actually happens between typing `SELECT * FROM t WHERE x > 5` and getting rows back.

## Goals

- Hand-written lexer (ply or pure python)
- Recursive descent parser producing an AST
- Logical and physical query plans
- Volcano-style executor with operators (Scan, Filter, Project, Sort, Limit)
- B-tree index on disk (split / merge / search from scratch)
- Tiny REPL `mysqldb>` for ad-hoc queries
- Benchmarks against sqlite for sanity checks

## Supported (planned) SQL subset

- `CREATE TABLE t (col TYPE, ...)`
- `INSERT INTO t VALUES (...)`
- `SELECT col, ... FROM t [WHERE expr] [ORDER BY col [ASC|DESC]] [LIMIT n]`
- `UPDATE t SET col = expr [WHERE expr]`
- `DELETE FROM t [WHERE expr]`

Types: `INTEGER`, `TEXT`, `NULL`. No floats / dates yet.

## Install

```
pip install -r requirements.txt
```

## Status

WIP. Lexer next, then parser.
