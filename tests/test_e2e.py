"""End-to-end SQL flow tests.

These exercise the whole pipeline: parser -> planner -> executor on the
Database wrapper. If something breaks in passing data between modules,
this is where it shows up.
"""

from src.database import Database


def test_create_select_round_trip():
    db = Database()
    db.execute("CREATE TABLE t (id INTEGER, name TEXT)")
    db.execute("INSERT INTO t VALUES (1, 'a')")
    db.execute("INSERT INTO t VALUES (2, 'b')")
    cols, rows = db.execute("SELECT * FROM t")
    assert cols == ["id", "name"]
    assert sorted(r[0] for r in rows) == [1, 2]


def test_select_with_where_and_order_and_limit():
    db = Database()
    db.execute("CREATE TABLE t (id INTEGER, n INTEGER)")
    for i in range(10):
        db.execute("INSERT INTO t VALUES (%d, %d)" % (i, 100 - i))
    _, rows = db.execute("SELECT id FROM t WHERE n > 95 ORDER BY n DESC LIMIT 3")
    ids = [r[0] for r in rows]
    assert ids == [0, 1, 2]


def test_update_then_delete():
    db = Database()
    db.execute("CREATE TABLE t (id INTEGER, x INTEGER)")
    for i in range(5):
        db.execute("INSERT INTO t VALUES (%d, %d)" % (i, i * 10))
    db.execute("UPDATE t SET x = 999 WHERE id = 2")
    _, rows = db.execute("SELECT x FROM t WHERE id = 2")
    assert rows == [[999]]
    db.execute("DELETE FROM t WHERE x > 100")
    _, rows = db.execute("SELECT * FROM t")
    assert len(rows) < 5


def test_text_with_special_chars():
    db = Database()
    db.execute("CREATE TABLE t (s TEXT)")
    db.execute("INSERT INTO t VALUES ('hi there')")
    _, rows = db.execute("SELECT * FROM t")
    assert rows[0][0] == "hi there"


def test_empty_result():
    db = Database()
    db.execute("CREATE TABLE t (a INTEGER)")
    _, rows = db.execute("SELECT * FROM t WHERE a > 5")
    assert rows == []


def test_insert_named_columns_partial():
    db = Database()
    db.execute("CREATE TABLE t (a INTEGER, b INTEGER, c INTEGER)")
    db.execute("INSERT INTO t (b, c) VALUES (5, 6)")
    _, rows = db.execute("SELECT * FROM t")
    assert rows == [[None, 5, 6]]


def test_order_by_two_keys():
    db = Database()
    db.execute("CREATE TABLE t (a INTEGER, b INTEGER)")
    db.execute("INSERT INTO t VALUES (1, 2)")
    db.execute("INSERT INTO t VALUES (1, 1)")
    db.execute("INSERT INTO t VALUES (2, 5)")
    _, rows = db.execute("SELECT * FROM t ORDER BY a ASC, b ASC")
    assert rows == [[1, 1], [1, 2], [2, 5]]


def test_or_combination():
    db = Database()
    db.execute("CREATE TABLE t (id INTEGER)")
    for i in range(5):
        db.execute("INSERT INTO t VALUES (%d)" % i)
    _, rows = db.execute("SELECT id FROM t WHERE id = 0 OR id = 4")
    ids = sorted(r[0] for r in rows)
    assert ids == [0, 4]


def test_index_creates_without_error():
    db = Database()
    db.execute("CREATE TABLE t (a INTEGER, b INTEGER)")
    for i in range(5):
        db.execute("INSERT INTO t VALUES (%d, %d)" % (i, i + 100))
    db.execute("CREATE INDEX my_idx ON t (a)")
    assert "my_idx" in db.indexes
    assert db.indexes["my_idx"].lookup(2) is not None


def test_multistatement_via_separate_calls():
    db = Database()
    db.execute("CREATE TABLE u (id INTEGER, name TEXT);")
    db.execute("INSERT INTO u VALUES (1, 'x');")
    db.execute("INSERT INTO u VALUES (2, 'y');")
    _, rows = db.execute("SELECT name FROM u WHERE id = 2;")
    assert rows == [["y"]]


def test_nulls_sort_last():
    db = Database()
    db.execute("CREATE TABLE t (a INTEGER)")
    db.execute("INSERT INTO t VALUES (3)")
    db.execute("INSERT INTO t VALUES (NULL)")
    db.execute("INSERT INTO t VALUES (1)")
    _, rows = db.execute("SELECT a FROM t ORDER BY a")
    vals = [r[0] for r in rows]
    assert vals == [1, 3, None]


def test_update_with_arithmetic():
    db = Database()
    db.execute("CREATE TABLE t (id INTEGER, score INTEGER)")
    db.execute("INSERT INTO t VALUES (1, 10)")
    db.execute("UPDATE t SET score = score * 2 + 1 WHERE id = 1")
    _, rows = db.execute("SELECT score FROM t WHERE id = 1")
    assert rows == [[21]]
