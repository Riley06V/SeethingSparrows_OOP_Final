TEST = python -m pytest
TEST_ARGS = -s --verbose --color=yes --import-mode=importlib --cov=. --cov-report=term-missing
TYPE_CHECK = mypy --strict --allow-untyped-decorators --ignore-missing-imports
STYLE_CHECK = flake8
SECURITY_CHECK = bandit
PROJECT = FinalProject

.PHONY: all
all: check-style check-type check-security test clean
	@echo "All checks passed"

.PHONY: check-type
check-type:
	@echo "Running type checking..."
	$(TYPE_CHECK) $(PROJECT)

.PHONY: check-style
check-style:
	@echo "Running style checking..."
	$(STYLE_CHECK) $(PROJECT)

.PHONY: check-security
check-security:
ifeq ($(shell which bandit), )
	@echo "bandit not found. Installing bandit..."
	pip install bandit
endif
	@echo "Running security check with Bandit..."
	bandit -r $(PROJECT)/src

.PHONY: test
test:
	@echo "Running tests with coverage..."
	PYTHONPATH=$(PROJECT):$(PROJECT)/src $(TEST) $(TEST_ARGS) $(PROJECT)/tests

.PHONY: clean
clean:
	rm -rf `find . -type d -name __pycache__`
	rm -rf `find . -type d -name .pytest_cache`
	rm -rf `find . -type d -name .mypy_cache`
	rm -rf `find . -name .hypothesis`
	rm -rf `find . -name .coverage`
	rm -rf `find . -type d -name htmlcov`