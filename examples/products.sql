-- products + pricing playground.
CREATE TABLE products (id INTEGER, name TEXT, price INTEGER, qty INTEGER);

INSERT INTO products VALUES (1, 'apple', 100, 50);
INSERT INTO products VALUES (2, 'banana', 30, 200);
INSERT INTO products VALUES (3, 'cherry', 500, 10);
INSERT INTO products VALUES (4, 'date', 250, 80);
INSERT INTO products VALUES (5, 'elder', 75, 300);

SELECT name, price FROM products WHERE price > 100;
SELECT name FROM products WHERE qty > 50 OR price > 400;
SELECT * FROM products ORDER BY price DESC LIMIT 3;

DELETE FROM products WHERE qty < 20;
SELECT * FROM products;
