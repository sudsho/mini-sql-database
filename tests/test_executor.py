from src.database import Database


def make_users():
    db = Database()
    db.execute("CREATE TABLE users (id INTEGER, name TEXT, age INTEGER)")
    db.execute("INSERT INTO users VALUES (1, 'alice', 30)")
    db.execute("INSERT INTO users VALUES (2, 'bob', 25)")
    db.execute("INSERT INTO users VALUES (3, 'carol', 40)")
    return db


def test_select_star():
    db = make_users()
    cols, rows = db.execute("SELECT * FROM users")
    assert cols == ["id", "name", "age"]
    assert len(rows) == 3


def test_select_specific_columns():
    db = make_users()
    cols, rows = db.execute("SELECT name FROM users")
    assert cols == ["name"]
    assert sorted(r[0] for r in rows) == ["alice", "bob", "carol"]


def test_where_eq():
    db = make_users()
    _, rows = db.execute("SELECT * FROM users WHERE name = 'alice'")
    assert len(rows) == 1
    assert rows[0][1] == "alice"


def test_where_gt():
    db = make_users()
    _, rows = db.execute("SELECT name FROM users WHERE age > 28")
    names = sorted(r[0] for r in rows)
    assert names == ["alice", "carol"]


def test_where_and():
    db = make_users()
    _, rows = db.execute("SELECT * FROM users WHERE age > 25 AND age < 40")
    assert len(rows) == 1
    assert rows[0][1] == "alice"


def test_where_or():
    db = make_users()
    _, rows = db.execute("SELECT * FROM users WHERE age = 25 OR age = 40")
    names = sorted(r[1] for r in rows)
    assert names == ["bob", "carol"]


def test_order_by_asc():
    db = make_users()
    _, rows = db.execute("SELECT name FROM users ORDER BY age")
    assert [r[0] for r in rows] == ["bob", "alice", "carol"]


def test_order_by_desc():
    db = make_users()
    _, rows = db.execute("SELECT name FROM users ORDER BY age DESC")
    assert [r[0] for r in rows] == ["carol", "alice", "bob"]


def test_limit():
    db = make_users()
    _, rows = db.execute("SELECT * FROM users LIMIT 2")
    assert len(rows) == 2


def test_update():
    db = make_users()
    db.execute("UPDATE users SET age = 99 WHERE name = 'alice'")
    _, rows = db.execute("SELECT age FROM users WHERE name = 'alice'")
    assert rows[0][0] == 99


def test_delete():
    db = make_users()
    db.execute("DELETE FROM users WHERE age > 30")
    _, rows = db.execute("SELECT * FROM users")
    assert len(rows) == 2


def test_empty_table():
    db = Database()
    db.execute("CREATE TABLE empty (id INTEGER)")
    _, rows = db.execute("SELECT * FROM empty")
    assert rows == []
