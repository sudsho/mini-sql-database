-- a slightly larger example: orders with line items.
CREATE TABLE orders (id INTEGER, customer TEXT, total INTEGER);
CREATE TABLE items  (order_id INTEGER, sku TEXT, qty INTEGER);

INSERT INTO orders VALUES (1, 'alice',   500);
INSERT INTO orders VALUES (2, 'bob',     120);
INSERT INTO orders VALUES (3, 'alice',   300);
INSERT INTO orders VALUES (4, 'carol',   75);

INSERT INTO items VALUES (1, 'book',    2);
INSERT INTO items VALUES (1, 'pen',     5);
INSERT INTO items VALUES (2, 'shirt',   1);
INSERT INTO items VALUES (3, 'lamp',    1);
INSERT INTO items VALUES (4, 'mug',     3);

-- joins aren't supported yet, but you can still do useful single-table queries.
SELECT * FROM orders WHERE customer = 'alice' ORDER BY total DESC;
SELECT sku, qty FROM items WHERE qty > 1;
SELECT * FROM orders WHERE total > 100 AND total < 400;
