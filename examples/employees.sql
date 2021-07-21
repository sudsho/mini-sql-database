-- employees, with an index on department.
CREATE TABLE employees (id INTEGER, name TEXT, dept TEXT, salary INTEGER);
CREATE INDEX emp_dept_idx ON employees (dept);

INSERT INTO employees VALUES (1, 'alice',   'eng',     85000);
INSERT INTO employees VALUES (2, 'bob',     'eng',     90000);
INSERT INTO employees VALUES (3, 'carol',   'sales',   70000);
INSERT INTO employees VALUES (4, 'dave',    'sales',   72000);
INSERT INTO employees VALUES (5, 'eve',     'support', 55000);
INSERT INTO employees VALUES (6, 'frank',   'eng',     95000);

SELECT name, salary FROM employees WHERE dept = 'eng' ORDER BY salary DESC;
SELECT name FROM employees WHERE salary > 80000 OR dept = 'support';
SELECT * FROM employees ORDER BY salary DESC LIMIT 3;
