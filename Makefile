.PHONY: install test smoke repl docker clean bench

install:
	pip install -r requirements.txt

test:
	pytest -q

smoke:
	python scripts/smoke.py

repl:
	python -m src

docker:
	docker build -t mini-sql-database:latest .

bench:
	python benchmarks/bench_inserts.py
	python benchmarks/bench_scan.py
	python benchmarks/bench_index_lookup.py

clean:
	rm -rf .pytest_cache __pycache__ */__pycache__ */*/__pycache__
	rm -f *.db *.mydb
