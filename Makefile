PYTHON ?= python
IMAGE_NAME ?= flask-app-simple
IMAGE_TAG ?= latest
PORT ?= 8080

.PHONY: help install run lint format test coverage smoke docker-build docker-run compose-up compose-down clean

help: ## Show available make targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## Install production and development dependencies
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements-dev.txt

run: ## Run the Flask development server
	$(PYTHON) run.py

lint: ## Run ruff linter
	ruff check .

format: ## Format Python files with ruff
	ruff format .

test: ## Run pytest test suite
	pytest -v

coverage: ## Run pytest with coverage report
	pytest -v --cov=app --cov-report=term-missing

smoke: ## Run smoke tests against a running instance (BASE_URL=http://127.0.0.1:8080)
	$(PYTHON) scripts/smoke_test.py --base-url http://127.0.0.1:$(PORT)

docker-build: ## Build the Docker image
	docker build -t $(IMAGE_NAME):$(IMAGE_TAG) .

docker-run: ## Run the container locally
	docker run --rm -p $(PORT):8080 --name $(IMAGE_NAME) $(IMAGE_NAME):$(IMAGE_TAG)

compose-up: ## Start services with Docker Compose
	docker compose up --build -d

compose-down: ## Stop Docker Compose services
	docker compose down

clean: ## Remove Python caches and test artifacts
	rm -rf __pycache__ tests/__pycache__ .pytest_cache .ruff_cache .coverage htmlcov coverage.xml
