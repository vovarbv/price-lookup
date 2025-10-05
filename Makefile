.PHONY: help setup install test clean run-cli run-api lint format

# Detect Python command (python3 or python)
PYTHON := $(shell command -v python3 2>/dev/null || command -v python 2>/dev/null)
VENV_BIN := venv/bin

# Detect OS for activation command
ifeq ($(OS),Windows_NT)
	VENV_ACTIVATE := venv\Scripts\activate
	VENV_PYTHON := venv\Scripts\python
	VENV_PIP := venv\Scripts\pip
else
	VENV_ACTIVATE := venv/bin/activate
	VENV_PYTHON := venv/bin/python
	VENV_PIP := venv/bin/pip
endif

help:
	@echo "Universal Price Lookup Tool - Make Commands"
	@echo ""
	@echo "Setup & Installation:"
	@echo "  make setup       - Create virtual environment and install all dependencies"
	@echo "  make install     - Install in development mode (after venv activated)"
	@echo ""
	@echo "Running:"
	@echo "  make run-cli     - Run CLI example query"
	@echo "  make run-api     - Start API server"
	@echo ""
	@echo "Testing:"
	@echo "  make test        - Run all tests"
	@echo "  make test-consensus - Test consensus validation feature"
	@echo ""
	@echo "Code Quality:"
	@echo "  make lint        - Run linters (mypy, etc.)"
	@echo "  make format      - Format code with black and isort"
	@echo ""
	@echo "Cleanup:"
	@echo "  make clean       - Remove virtual environment and cache files"
	@echo ""
	@echo "First time setup: make setup"

setup:
	@echo "Checking Python installation..."
	@if [ -z "$(PYTHON)" ]; then \
		echo "❌ Error: Python not found. Please install Python 3.9+"; \
		exit 1; \
	fi
	@echo "✓ Found Python: $(PYTHON)"
	@echo ""
	@echo "Creating virtual environment..."
	@if ! $(PYTHON) -m venv venv 2>/dev/null; then \
		echo ""; \
		echo "❌ Error: python3-venv not installed"; \
		echo ""; \
		echo "Ubuntu/Debian: sudo apt install python3-venv"; \
		echo "Fedora/RHEL:   sudo dnf install python3-virtualenv"; \
		echo "macOS:         (should work by default)"; \
		echo "Windows:       (should work by default)"; \
		echo ""; \
		exit 1; \
	fi
	@echo "✓ Virtual environment created"
	@echo ""
	@echo "Installing dependencies..."
	$(VENV_PIP) install --upgrade pip
	$(VENV_PIP) install -r requirements.txt
	@echo ""
	@echo "Setting up environment file..."
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "✓ Created .env from .env.example"; \
		echo "⚠️  IMPORTANT: Edit .env and add your API keys:"; \
		echo "   - OPENROUTER_API_KEY (get from https://openrouter.ai/keys)"; \
		echo "   - LLAMA_CLOUD_API_KEY (get from https://cloud.llamaindex.ai/)"; \
	else \
		echo "✓ .env already exists (skipping)"; \
	fi
	@echo ""
	@echo "✅ Setup complete!"
	@echo ""
	@echo "Next steps:"
	@echo "  1. Edit .env and add your API keys"
	@echo "  2. Activate virtual environment: source venv/bin/activate"
	@echo "  3. Run a test query: make run-cli"

install:
	pip install -e .

test:
	@echo "Running test suite..."
	python tests/test_task_requirements.py
	python tests/test_fedex_rates.py
	python tests/test_spare_parts.py

test-consensus:
	python test_consensus.py

run-cli:
	@echo "Running example CLI query..."
	python cli.py "FedEx 2Day, Zone 5, 3 lb" FedEx_Standard_List_Rates_2025.pdf

run-api:
	@echo "Starting API server on http://localhost:5000"
	python api.py

lint:
	@echo "Running type checker..."
	-mypy price_lookup/
	@echo "✓ Linting complete"

format:
	@echo "Formatting code..."
	black price_lookup/ cli.py api.py tests/
	isort price_lookup/ cli.py api.py tests/
	@echo "✓ Formatting complete"

clean:
	@echo "Cleaning up..."
	rm -rf venv/
	rm -rf __pycache__/
	rm -rf price_lookup/__pycache__/
	rm -rf tests/__pycache__/
	rm -rf .pytest_cache/
	rm -rf *.egg-info/
	rm -rf dist/
	rm -rf build/
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	@echo "✓ Cleanup complete"

.DEFAULT_GOAL := help
