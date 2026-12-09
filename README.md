# Azure Functions Scaffold

> Part of the **Azure Functions Python DX Toolkit** — dogfood-tested by [azure-functions-cookbook-python](https://github.com/yeongseon/azure-functions-cookbook-python).


[![PyPI](https://img.shields.io/pypi/v/azure-functions-scaffold.svg)](https://pypi.org/project/azure-functions-scaffold/)
[![Python Version](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue)](https://pypi.org/project/azure-functions-scaffold/)
[![CI](https://github.com/yeongseon/azure-functions-scaffold-python/actions/workflows/ci-test.yml/badge.svg)](https://github.com/yeongseon/azure-functions-scaffold-python/actions/workflows/ci-test.yml)
[![Docs](https://img.shields.io/badge/docs-yeongseon.dev-blue)](https://yeongseon.dev/azure-functions-python/scaffold/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Read this in: [한국어](README.ko.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md)

Generate a layered Azure Functions Python v2 starter, then own and edit the code.
The CLI handles generation, not hosting or production security.

Python version support: 3.11-3.14 are GA on Azure Functions. See [Python version support](docs/guide/configuration.md#python-version-support).

## Installation

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install azure-functions-scaffold
```

Use Python 3.11–3.14. On Windows activate with
`.venv\Scripts\Activate.ps1` in PowerShell instead. This quickstart was verified
against **PyPI 0.9.1**, not a source checkout. Python 3.10 resolves an older
package; use a supported interpreter. Repository `main` contains unreleased
template and CLI changes. Inspect the output from your installed version.

## Quick Start

After installation, choose the HTTP API starter and generate a project:

Prerequisites: Python 3.11 through 3.14 and
[Azure Functions Core Tools](https://learn.microsoft.com/azure/azure-functions/functions-run-local).

```bash
afs api new --help
afs api new my-api --python-version 3.11
cd my-api
python -m pip install -e .
```

`afs new` is the shortcut for `afs api new`: both select HTTP, strict tooling,
OpenAPI, validation and Doctor. To select a preset or feature flags yourself,
use `afs advanced new --help`; those flags are not accepted by `afs api new`.

Create an ignored `local.settings.json` in the generated project for this
HTTP-only health check:

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "",
    "FUNCTIONS_WORKER_RUNTIME": "python"
  }
}
```

The generated example settings select Azurite instead. If you retain
`UseDevelopmentStorage=true`, start Azurite first. Do not reuse the empty-storage
HTTP configuration for storage-backed workers. No webhook secret or Azure
credentials are required for health.

With the environment active, start the host from `my-api/`:

```bash
func start
```

In another terminal:

```bash
curl "http://localhost:7071/api/health"
```

Verified response: HTTP **200**, `Content-Type: application/json`:

```json
{"status": "ok"}
```

Verified with Python 3.11 and Core Tools 4.8.0 (port 7084 to avoid another local
host). If Core Tools is missing, generation and dependency installation can
still succeed, but you cannot verify an HTTP response until it is installed.
See [Getting Started](docs/guide/getting-started.md) for the full flow and
[security](docs/guide/security.md) for version-specific limitations. Local
Core Tools requests do not enforce function keys by default.

Project names must start with an alphanumeric character and use only letters,
numbers, hyphens, or underscores.

## Why `afs new` instead of `func init`?

`afs new` is **not** a replacement for [Azure Functions Core Tools](https://learn.microsoft.com/azure/azure-functions/functions-run-local). It complements them. Use whichever fits your situation.

| Concern | `func init` + `func new` (official) | `afs new` (this project) |
|---|---|---|
| Maintained by | Microsoft | Community |
| Scope | Minimal Functions skeleton | Opinionated, production-leaning starter |
| Project layout | Bare `function_app.py` + `host.json` | Layered: `app/functions/`, `app/services/`, `app/schemas/`, tests, CI |
| Auth defaults | Review the generated trigger | Version- and route-specific; see [security](docs/guide/security.md) |
| Logging | `logging` stdlib | `azure-functions-logging` structured JSON, pre-wired |
| Observability | None pre-wired | Optional `azure-functions-doctor` health checks |
| OpenAPI | None | Optional `azure-functions-openapi` Swagger UI |
| Validation | None | Optional `azure-functions-validation` (Pydantic) |
| Test scaffolding | None | `pytest` setup + sample tests |
| CI | None pre-wired | Optional with `--github-actions` |
| Templates | Per-trigger blank function | Trigger + business-pattern templates (HTTP CRUD, webhook, queue worker, etc.) |
| Re-entry | One-shot | `afs api add`, `afs advanced add`, `afs api add-route` extend the same project |
| Lock-in | None | Generates code; no runtime dependency on `afs` after scaffolding |

**Pick `func init`** when you want the smallest possible starting point, are following Microsoft's official tutorials, or need to match the exact layout used in Azure Functions documentation.

**Pick `afs new`** when you want a production-oriented project that already has structured logging, sane auth defaults, and an opinionated layered structure (OpenAPI, request validation and Doctor included), and you can extend it later with `afs api add` / `afs advanced add`. A GitHub Actions CI workflow is opt-in with `--github-actions`; it is not generated by default.

`afs new` is the opinionated production API starter, not the lightest one. For a smaller generated project use `afs advanced new --preset minimal <name>` (same layered layout, runtime dependencies reduced to `azure-functions`, `azure-functions-logging` and `orjson`, no generated tests or dev tooling); for the smallest possible start use `func init`. See [Choosing an HTTP starter](docs/guide/templates.md#choosing-an-http-starter) for the measured comparison.

You can also start with `func init` and migrate manually; `afs new` does not lock you in. The generated project is plain Azure Functions Python code - no runtime dependency on this CLI.

## Why Use It

Starting a new Azure Functions project means setting up `host.json`,
`function_app.py`, directories, dependencies and tooling. Scaffold provides an
opinionated starting point; review its generated code before deployment.

```mermaid
flowchart TD
    CLI["CLI arguments"] --> C["Options and preset"]
    C --> T["Bundled template selection"]
    T --> R["Render project files"]
    R --> P["Generated Python project"]
    P --> F["Install dependencies and run Core Tools"]
```
## Scope

- Azure Functions Python **v2 programming model**
- Decorator-based `func.FunctionApp()` applications
- CLI-driven project generation and expansion
- Templates for HTTP, Timer, Queue, Blob, Service Bus, Event Hub, Cosmos DB, Durable Functions, AI (Azure OpenAI), and LangGraph agents

This tool generates project scaffolds. It does **not** provide runtime libraries.

## What this package does not do

This package does not own:

- **Runtime behavior** — intent commands choose optional package wiring during generation, but runtime logic belongs to those packages
- **API documentation** — use [`azure-functions-openapi`](https://github.com/yeongseon/azure-functions-openapi-python) for API documentation and spec generation
- **Request validation** — use [`azure-functions-validation`](https://github.com/yeongseon/azure-functions-validation-python) for request/response validation and serialization
- **Database bindings** — use [`azure-functions-db`](https://github.com/yeongseon/azure-functions-db-python) for database input/output bindings

## Features

- Top-level shortcut: `afs new` creates an API project with production defaults
- Intent-based command groups: `afs api`, `afs worker`, `afs ai`, and `afs advanced`
- API project commands: `afs api new`, `afs api add`, `afs api add-route`, and `afs api add-resource`
- Worker project commands: `afs worker timer|queue|blob|servicebus|eventhub`
- AI project command: `afs ai agent` for LangGraph scaffolds
- Advanced power-user commands: `afs advanced new`, `afs advanced add`, `afs advanced add-route`, and `afs advanced add-resource`
- Optional feature flags (`--with-openapi`, `--with-validation`, `--with-doctor`) and `--preset minimal|standard|strict` available via `afs advanced new`
- Discovery commands: `afs templates` and `afs presets`
- Short alias: `afs` is the primary CLI entry point for `azure-functions-scaffold`

## What You Get

This is the actual **0.9.1 HTTP API starter** layout, abbreviated only by
omitting package `__init__.py` files. Other templates do not necessarily include
`schemas/`, `dependencies/`, or `config.py`; minimal omits tests.

```text
my-api/
|- function_app.py          # Azure Functions v2 entrypoint
|- host.json                # Runtime configuration
|- local.settings.json.example
|- pyproject.toml           # Dependencies and tooling config
|- requirements.txt         # Generated deployment dependencies
|- Makefile
|- README.md
|- .funcignore
|- .gitignore
|- app/
|  |- core/
|  |  |- config.py          # Application settings
|  |  `- logging.py         # Structured JSON logging
|  |- dependencies/
|  |  `- __init__.py        # Shared dependencies
|  |- functions/
|  |  |- health.py          # Health check (Blueprint)
|  |  `- webhooks.py        # Webhook receiver (Blueprint)
|  |- schemas/
|  |  |- health.py
|  |  `- webhooks.py        # Webhook request/response models
|  `- services/
|     |- health_service.py   # Health check logic
|     `- webhook_service.py  # Webhook processing logic
`- tests/
   |- test_health.py        # Health endpoint tests
   `- test_webhooks.py      # Webhook endpoint tests
```

Why this layout works:

- Keep trigger-specific code in `app/functions`.
- Keep reusable business rules in `app/services`.
- Keep model contracts in `app/schemas`.
- Keep observability and runtime helpers in `app/core`.
- Keep integration checks in `tests`.

Compare [template-specific output and presets](docs/guide/project-structure.md)
before choosing a starter. A CI workflow is added only with `--github-actions`;
the tree above does not contain one.

## Templates

| Template | Command | Use Case |
| --- | --- | --- |
| http | `afs new my-api` | REST APIs, webhooks |
| timer | `afs worker timer my-job` | Scheduled tasks, cron |
| queue | `afs worker queue my-worker` | Message processing (Azurite) |
| blob | `afs worker blob my-blob` | File processing (Azurite) |
| servicebus | `afs worker servicebus my-bus` | Enterprise messaging |
| eventhub | `afs worker eventhub my-hub` | High-throughput event stream ingestion |
| cosmosdb | `afs advanced new --template cosmosdb my-processor` | Cosmos DB change feed processing |
| durable | `afs advanced new --template durable my-workflow` | Orchestrated workflows with fan-out |
| ai | `afs advanced new --template ai my-ai-api` | Azure OpenAI chat completion endpoint |
| langgraph | `afs ai agent my-agent` | LangGraph AI agent deployment |

Note: `afs` is short for `azure-functions-scaffold`. Both work.

Template defaults:

**Security change for new projects:** LangGraph execution now defaults to FUNCTION.
Only `LANGGRAPH_PUBLIC_DEMO=true` in the generated project enables anonymous graph
routes: only the exact lowercase string `true` opts in. A template-owned Python
`UserWarning` during indexing is visible in local Core Tools output. Local `func start` does not enforce keys, so local
development is unchanged. Existing projects are not migrated. Function keys are not
per-user authorization. Review [generated-app security](docs/guide/security.md) and
[SECURITY.md](SECURITY.md) before deployment.

- `http`: health endpoint and webhook receiver with HMAC signature verification.
- `timer`: scheduled trigger using NCRONTAB expression settings.
- `queue`: Storage Queue trigger ready for local Azurite development.
- `blob`: Blob trigger scaffold for file-ingestion pipelines.
- `servicebus`: Service Bus trigger scaffold with development placeholders.
- `eventhub`: Event Hub trigger scaffold using `EventHubConnection` for high-throughput event streams.
- `cosmosdb`: Cosmos DB change feed processor with `CosmosDBConnection` and lease container.
- `durable`: Durable Functions orchestrator with HTTP starter, orchestrator, and activity example (requires Azurite).
- `ai`: Azure OpenAI chat endpoint requiring `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, and `AZURE_OPENAI_DEPLOYMENT` settings.

## Optional Features

Intent commands pre-select optional features based on project intent:

- `afs api new <name>` (or `afs new <name>`) includes OpenAPI, validation, and doctor integration
- `afs worker <trigger> <name>` and `afs ai agent <name>` apply trigger-specific defaults

Use `afs advanced new <name>` when you need direct control over feature flags:

- `--with-openapi` - Swagger UI + OpenAPI spec endpoints
- `--with-validation` - Pydantic request/response validation
- `--with-doctor` - Health check diagnostics
- `--azd` - Generate `azure.yaml` service configuration. Provisioning files under `infra/` are user-provided.
- `--preset minimal|standard|strict` - Tooling level

## Expand Your Project

### Add a route

Add a lightweight HTTP endpoint (blueprint + test):

```bash
afs api add-route status --project-root ./my-api
```

### Add a resource

Add a full CRUD resource with blueprint, service, schema, and test:

```bash
afs api add-resource products --project-root ./my-api
```

### Add a function

Add a single HTTP function module:

```bash
afs api add get-user --project-root ./my-api
```

### Add non-HTTP triggers

```bash
afs advanced add timer cleanup --project-root ./my-api
afs advanced add queue sync-jobs --project-root ./my-api
afs advanced add blob ingest-reports --project-root ./my-api
afs advanced add servicebus process-events --project-root ./my-api
```

Preview additions before writing files:

```bash
afs api add-resource products --project-root ./my-api --dry-run
```

Common expansion flow:

1. Add API endpoints with `afs api add-route <name>` for simple routes or `afs api add-resource <name>` for full CRUD.
2. Add non-HTTP triggers with `afs advanced add <trigger> <name>`.
3. Implement business logic under `app/services`.
4. Update contracts in `app/schemas` if needed.
5. Add or update tests in `tests`.

## Deploy

Use the canonical [Deploy to Azure](docs/deployment.md) guide after local
verification. Generation does not provision infrastructure, configure managed
identity or grant resource permissions. Do not commit `local.settings.json` or
copy development secrets into deployment configuration. Cloud deployment was
not part of this quickstart verification.

## Documentation

- Full docs: [yeongseon.dev/azure-functions-python/scaffold](https://yeongseon.dev/azure-functions-python/scaffold/)
- Python version support: [`docs/guide/configuration.md#python-version-support`](docs/guide/configuration.md#python-version-support)
- Getting Started: [`docs/guide/getting-started.md`](docs/guide/getting-started.md)
- CLI Reference: [`docs/reference/cli.md`](docs/reference/cli.md)
- Project Structure: [`docs/guide/project-structure.md`](docs/guide/project-structure.md)
- Templates: [`docs/guide/templates.md`](docs/guide/templates.md)
- Troubleshooting: [`docs/guide/troubleshooting.md`](docs/guide/troubleshooting.md)

## Development

Use Makefile commands as the canonical entry points:

```bash
make install
make doctor      # read-only: reports missing required tools, changes nothing
make check-all
make docs
make build
```

For jobs that provision their own Python, `make install-ci` installs the project with its `dev` and
`docs` extras into the interpreter you select (`make install-ci PYTHON=python3.12`) instead of
creating the Hatch environment.

## Ecosystem

This package is part of the **Azure Functions Python DX Toolkit**.

**Design principle:** `azure-functions-scaffold` owns project generation and template expansion. It does not provide runtime libraries — runtime behavior belongs to [`azure-functions-openapi`](https://github.com/yeongseon/azure-functions-openapi-python) (API documentation and spec generation), [`azure-functions-validation`](https://github.com/yeongseon/azure-functions-validation-python) (request/response validation), and [`azure-functions-langgraph`](https://github.com/yeongseon/azure-functions-langgraph-python) (LangGraph runtime exposure).

| Package | Role |
|---------|------|
| [azure-functions-openapi-python](https://github.com/yeongseon/azure-functions-openapi-python) | OpenAPI spec generation and Swagger UI |
| [azure-functions-validation-python](https://github.com/yeongseon/azure-functions-validation-python) | Request/response validation and serialization |
| [azure-functions-db-python](https://github.com/yeongseon/azure-functions-db-python) | SQLAlchemy-powered DB integration helpers (poll-based pseudo trigger, input/output/client injection) |
| [azure-functions-langgraph-python](https://github.com/yeongseon/azure-functions-langgraph-python) | LangGraph deployment adapter for Azure Functions |
| **azure-functions-scaffold-python** | Project scaffolding CLI |
| [azure-functions-logging-python](https://github.com/yeongseon/azure-functions-logging-python) | Structured logging and observability |
| [azure-functions-doctor-python](https://github.com/yeongseon/azure-functions-doctor-python) | Pre-deploy diagnostic CLI |
| [azure-functions-cookbook-python](https://github.com/yeongseon/azure-functions-cookbook-python) | Dogfood examples — runnable recipes that exercise the full toolkit |

## For AI Coding Assistants

This package includes `llms.txt` and `llms-full.txt` files in the repository root designed specifically for LLM-assisted development:

- **`llms.txt`** — Concise overview of the CLI, commands, templates, and quick start
- **`llms-full.txt`** — Complete CLI reference with all options, patterns, and workflows

Use these files to provide context to AI coding assistants when working with Azure Functions scaffolding.

Reference:
- Repository: https://github.com/yeongseon/azure-functions-scaffold-python
- Issue: [#40](https://github.com/yeongseon/azure-functions-scaffold-python/issues/40)

## Contributing

Newcomers welcome! See [Contributing Guide](CONTRIBUTING.md) for setup and PR workflow. Browse [good first issue](https://github.com/yeongseon/azure-functions-scaffold-python/labels/good%20first%20issue) for bounded starter tasks, or [help wanted](https://github.com/yeongseon/azure-functions-scaffold-python/labels/help%20wanted) for tasks that may need more codebase context. Comment on an issue to request assignment. Even if these lists are empty, you're welcome to open an issue or suggest a small documentation improvement.

## Disclaimer

This project is an independent community project and is not affiliated with,
endorsed by, or maintained by Microsoft.

Azure and Azure Functions are trademarks of Microsoft Corporation.

## License

MIT
