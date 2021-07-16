-- create a tiny users table and play with it.
CREATE TABLE users (id INTEGER, name TEXT, age INTEGER);

INSERT INTO users VALUES (1, 'alice', 30);
INSERT INTO users VALUES (2, 'bob', 25);
INSERT INTO users VALUES (3, 'carol', 40);
INSERT INTO users VALUES (4, 'dave', 35);

SELECT * FROM users;
SELECT name FROM users WHERE age > 28 ORDER BY age DESC;
SELECT name, age FROM users WHERE age > 25 AND age < 40;
SELECT * FROM users ORDER BY name LIMIT 2;

UPDATE users SET age = age + 1 WHERE name = 'alice';
SELECT * FROM users WHERE name = 'alice';

DELETE FROM users WHERE age > 35;
SELECT * FROM users;
