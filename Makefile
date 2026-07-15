PYTHON ?= python

install:
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements-dev.txt

up:
	docker compose up -d

down:
	docker compose down

test-db:
	$(PYTHON) scripts/test_database_connection.py

inspect:
	$(PYTHON) scripts/inspect_dataset.py $(file)

etl:
	$(PYTHON) scripts/run_etl.py $(file) --table $(table)

test:
	$(PYTHON) -m pytest

lint:
	$(PYTHON) -m ruff check .

format:
	$(PYTHON) -m black .

typecheck:
	$(PYTHON) -m mypy etl ai api ml

api:
	$(PYTHON) -m uvicorn api.main:app --reload
