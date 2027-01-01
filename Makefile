PYTHON ?= python3

.PHONY: help check check-changed test catalog hooks secrets

help:
	@echo "make check          check every script and file in the repository"
	@echo "make check-changed  check only what changed compared with origin/main"
	@echo "make test           run the unit tests for the checker"
	@echo "make catalog        list the scripts from their headers"
	@echo "make hooks          install the pre-commit hooks (needs pre-commit)"
	@echo "make secrets        scan the working tree and history with gitleaks (needs gitleaks)"

check:
	$(PYTHON) tools/check_scripts.py

check-changed:
	$(PYTHON) tools/check_scripts.py --changed-since origin/main

test:
	$(PYTHON) -m unittest discover -s tests

catalog:
	$(PYTHON) tools/catalog.py

hooks:
	pre-commit install

secrets:
	gitleaks dir . --redact --no-banner
	gitleaks git . --redact --no-banner
