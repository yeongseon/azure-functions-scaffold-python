VENV_DIR := .venv
# The interpreter you select: it builds the virtual environment and receives `make install-ci`.
PYTHON ?= python3
UV ?= uv
HATCH := $(VENV_DIR)/bin/hatch

# uv builds the bootstrap environment and installs Hatch into it. It is required only when there is
# something to create or install, so a checkout that is already bootstrapped needs no uv.
REQUIRE_UV = command -v "$(UV)" >/dev/null || { echo "uv is required to bootstrap or install; install it from https://docs.astral.sh/uv/getting-started/installation/" >&2; exit 1; }

# Idempotent: creates the virtual environment only while it is missing and installs Hatch only while
# it is missing or is not an executable regular file. uv does not put pip in the environment, and
# nothing upgrades or reinstalls uv.
.PHONY: bootstrap
bootstrap:
	@if [ ! -f "$(HATCH)" ] || [ ! -x "$(HATCH)" ]; then \
		$(REQUIRE_UV); \
		{ [ -d "$(VENV_DIR)" ] || "$(UV)" venv --no-python-downloads --python "$(PYTHON)" "$(VENV_DIR)"; } && \
		echo "Installing Hatch into $(VENV_DIR)..." && \
		"$(UV)" pip install --quiet --python "$(VENV_DIR)/bin/python" hatch; \
	fi

.PHONY: ensure-hatch
ensure-hatch: bootstrap

.PHONY: install
install: ensure-hatch
	@$(HATCH) env create
	@if [ -n "$$CI" ]; then \
		echo "CI detected: skipping pre-commit hook installation"; \
	else \
		$(MAKE) precommit-install; \
	fi

# Installs into the selected interpreter (PYTHON), never into Hatch's default environment.
.PHONY: install-ci
install-ci:
	@$(REQUIRE_UV)
	@"$(UV)" pip install --system --python "$(PYTHON)" -e ".[dev,docs]"

.PHONY: shell
shell: ensure-hatch
	@$(HATCH) shell

.PHONY: reset
reset: clean-all install
	@echo "Project reset complete."

.PHONY: hatch-clean
hatch-clean: ensure-hatch
	@$(HATCH) env remove || echo "No hatch environment to remove"

.PHONY: format
format: ensure-hatch
	@$(HATCH) run format

.PHONY: format-check
format-check: ensure-hatch
	@$(HATCH) run format-check

.PHONY: style
style: ensure-hatch
	@$(HATCH) run style

.PHONY: typecheck
typecheck: ensure-hatch
	@$(HATCH) run typecheck

.PHONY: lint
lint: ensure-hatch
	@$(HATCH) run lint

.PHONY: security
security: ensure-hatch
	@$(HATCH) run security
	@$(MAKE) security-bandit security-rendered

# Security entry points are separate to minimize verification-branch conflicts.
SECURITY_RUN ?= $(HATCH) run python
SECURITY_OUTPUT ?= security-results
AUDIT_SITE_PACKAGES ?=
CANDIDATE_NAME ?= azure-functions-scaffold
CANDIDATE_VERSION ?=
AUDIT_FLAGS ?=
SEMGREP_OUTCOME ?=

.PHONY: security-rendered security-bandit security-semgrep security-audit security-audit-report security-host security-contracts
security-rendered:
	@$(SECURITY_RUN) -m tools.rendered_security --output $(SECURITY_OUTPUT)/rendered
security-bandit:
	@$(SECURITY_RUN) -m tools.security_evidence bandit --output $(SECURITY_OUTPUT)/bandit
security-semgrep:
	@status=0; $(SECURITY_RUN) -m tools.security_evidence semgrep --outcome "$(SEMGREP_OUTCOME)" --output $(SECURITY_OUTPUT)/semgrep || status=$$?; test $$status -eq 0 -o $$status -eq 3
security-audit:
	@$(SECURITY_RUN) -m tools.dependency_audit_policy --site-packages "$(AUDIT_SITE_PACKAGES)" --candidate-name "$(CANDIDATE_NAME)" --candidate-version "$(CANDIDATE_VERSION)" $(AUDIT_FLAGS) --output $(SECURITY_OUTPUT)
security-audit-report:
	@status=0; $(MAKE) security-audit || status=$$?; echo "Reporting-only dependency audit exit code: $$status"
security-host:
	@RUN_LOCAL_HOST_SECURITY=true $(HATCH) run pytest -o addopts= tests/test_generated_langgraph_host_security.py
security-contracts:
	@$(HATCH) run pytest -o addopts= tests/test_rendered_security.py tests/test_generated_security_defaults.py tests/test_generated_webhook_boundaries.py

.PHONY: lint-workflows
lint-workflows: ensure-hatch
	@$(HATCH) run python tools/lint_workflow_pins.py
	@$(HATCH) run python tools/lint_hatch_matrix.py

# Read-only: compares Git tags, GitHub Releases, CHANGELOG.md and PyPI. Needs network and a token
# to stay under GitHub's anonymous rate limit: GH_TOKEN=$(gh auth token) make release-audit
.PHONY: release-audit
release-audit: ensure-hatch
	@$(HATCH) run python -m tools.release_audit audit

# `lint` already runs the type check (see [tool.hatch.envs.default.scripts]), so check is lint.
.PHONY: check
check: lint
	@echo "Lint and type check passed."

.PHONY: check-all
check-all: ensure-hatch
	@$(MAKE) check
	@$(MAKE) lint-workflows
	@$(MAKE) test
	@$(MAKE) security
	@echo "All checks passed including tests and security scan."

.PHONY: precommit
precommit: ensure-hatch
	@$(HATCH) run precommit

.PHONY: precommit-install
precommit-install: ensure-hatch
	@$(HATCH) run precommit-install

.PHONY: test
test: ensure-hatch
	@echo "Running tests..."
	@$(HATCH) run test

.PHONY: cov
cov: ensure-hatch
	@$(HATCH) run cov
	@echo "Open htmlcov/index.html in your browser to view the coverage report."
	@echo "coverage.xml generated for Codecov upload."

.PHONY: e2e-local
e2e-local: ensure-hatch
	@echo "Running e2e tests against local Azurite (E2E_BASE_URL=http://localhost:7071)..."
	@E2E_BASE_URL=http://localhost:7071 $(HATCH) run e2e-azure

.PHONY: e2e-azure
e2e-azure: ensure-hatch
	@echo "Running e2e tests against Azure (E2E_BASE_URL must be set)..."
	@$(HATCH) run e2e-azure

.PHONY: build
build: ensure-hatch
	@$(HATCH) build

.PHONY: publish-test
publish-test: ensure-hatch
	@$(HATCH) publish --repo test

.PHONY: version
version: ensure-hatch
	@echo "Current version:"
	@$(HATCH) version

.PHONY: docs
docs:
	@if [ -n "$$CI" ]; then \
		echo "CI detected: running MkDocs directly"; \
		pip install "mkdocs<2.0" "mkdocs-material<10.0" "mkdocstrings[python]<1.0" > /dev/null 2>&1; \
		mkdocs build; \
	else \
		$(MAKE) ensure-hatch > /dev/null; \
		$(HATCH) run mkdocs build; \
	fi

.PHONY: docs-serve
docs-serve: ensure-hatch
	@$(HATCH) run docs

# Read-only: reports on tools and never installs or writes anything. Fails (non-zero) when a
# required tool is missing or the interpreter is older than Python 3.11.
REQUIRED_TOOLS ?= $(PYTHON) $(HATCH) git
OPTIONAL_TOOLS ?= func azurite

.PHONY: doctor
doctor:
	@status=0; \
	for tool in $(REQUIRED_TOOLS); do \
		if ! command -v "$$tool" > /dev/null 2>&1; then \
			echo "MISSING  $$tool"; status=1; \
		elif [ "$$tool" = "$(PYTHON)" ] && ! "$$tool" -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then \
			echo "TOO OLD  $$tool (Python 3.11 or newer is required)"; status=1; \
		else \
			echo "ok       $$tool"; \
		fi; \
	done; \
	echo "Optional (only make e2e-local and make security-host run a Functions host):"; \
	for tool in $(OPTIONAL_TOOLS); do \
		if command -v "$$tool" > /dev/null 2>&1; then echo "ok       $$tool"; else echo "absent   $$tool"; fi; \
	done; \
	[ $$status -eq 0 ] || echo "Not ready: make install creates $(HATCH); PYTHON=python3.12 selects another interpreter."; \
	exit $$status

.PHONY: clean
clean:
	@rm -rf *.egg-info dist build __pycache__ .pytest_cache

.PHONY: clean-all
clean-all: clean
	@find . -type d -name "__pycache__" -exec rm -rf {} +
	@find . -type f \( -name "*.pyc" -o -name "*.pyo" \) -delete
	@rm -rf .mypy_cache .ruff_cache .pytest_cache .coverage coverage.xml htmlcov .DS_Store $(VENV_DIR) site

.PHONY: help
help:
	@echo "Available commands:" && \
	grep -E '^\.PHONY: ' Makefile | cut -d ':' -f2 | xargs -n1 echo "  - make"
