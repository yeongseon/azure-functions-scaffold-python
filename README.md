# Azure Functions Scaffold

[![PyPI](https://img.shields.io/pypi/v/azure-functions-scaffold.svg)](https://pypi.org/project/azure-functions-scaffold/)
[![CI](https://github.com/yeongseon/azure-functions-scaffold-python/actions/workflows/ci-test.yml/badge.svg)](https://github.com/yeongseon/azure-functions-scaffold-python/actions/workflows/ci-test.yml)
[![Docs](https://img.shields.io/badge/docs-yeongseon.dev-blue)](https://yeongseon.dev/azure-functions-python/scaffold/)

Read this in: [한국어](README.ko.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md)

Generate a layered Azure Functions Python v2 starter, then own and edit the code.
Choose scaffold for pre-wired logging, API integrations and tests rather than a
bare function. The CLI generates code; it does not host your app or make it
production-secure. For the smallest official skeleton, use Microsoft's Core Tools.

## Installation

Use Python 3.11–3.14; this walkthrough targets **3.11**. On Linux/macOS:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install azure-functions-scaffold
```

On Windows activate with `.venv\Scripts\Activate.ps1` in PowerShell instead.
Verified against the latest published **PyPI 0.10.0**, not a source checkout.
Repository `main` contains unreleased changes; inspect your installed output.
Python 3.10 resolves an older package; use a supported interpreter.

## Quick Start

Generate an HTTP API and run its tests. No Azure account is needed:

```bash
afs api new my-api --python-version 3.11
cd my-api
python -m pip install -e '.[dev]'
python -m pytest -q
```

Expected summary: template `http`, preset `strict`, Python `3.11`, features
`openapi, validation, doctor`. The unmodified published starter reports
**15 passed**. Generation does not install dependencies or start a host.
Project names must start with an alphanumeric character and contain only letters,
numbers, hyphens or underscores. Use `afs api new --help` to inspect options;
presets and feature flags belong to `afs advanced new --help`, not `afs api new`.
See the [command and option reference](docs/reference/cli.md#command-overview).

For a real HTTP request, install [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local),
then create an ignored `local.settings.json` in `my-api/`:

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "",
    "FUNCTIONS_WORKER_RUNTIME": "python"
  }
}
```

This empty-storage configuration is for the **HTTP health check only**.
The generated example instead selects Azurite; start it first if you retain
`UseDevelopmentStorage=true`. Do not reuse the HTTP-only settings for workers.
No webhook secret or Azure credentials are needed for health.

With the environment active, start the host from `my-api/`:

```bash
func start
```

In another terminal:

```bash
curl "http://localhost:7071/api/health"
```

Expected HTTP **200**, `Content-Type: application/json`:

```json
{"status": "ok"}
```

Rechecked with PyPI 0.10.0, Python 3.11.18 and Core Tools 4.17.0 (linux-arm64,
with an unofficial worker-module overlay) on a non-default port. Without Core Tools, tests/imports can pass but HTTP execution remains
unverified. Local requests do not enforce function keys by default.
The [Getting Started guide](docs/guide/getting-started.md) owns the full
walkthrough, API URLs and verification boundaries.

## Why `afs new` instead of `func init`?

- **Choose `func init`** for the smallest Microsoft-maintained skeleton or to
  follow official Azure Functions tutorials exactly.
- **Choose scaffold** for layered code, structured logging, sample tests and
  preselected OpenAPI, validation and Doctor integrations. GitHub Actions is
  opt-in with `--github-actions`.

`afs new` is a shortcut for `afs api new`, not a replacement for Core Tools.
For reduced dependencies and tooling, compare the
[HTTP starters and presets](docs/guide/templates.md#choosing-an-http-starter).
Generated projects have no runtime dependency on this CLI.

## Why Use It

Spend less time setting up `host.json`, `function_app.py`, application directories
and tooling. Review and adapt the generated code before deployment.

## Scope

Project generation and expansion for the Azure Functions Python **v2 programming
model**. See [Python version support](docs/guide/configuration.md#python-version-support).

## What this package does not do

It does not provision infrastructure, configure identity, provide production
authorization or implement runtime integrations. See the [security guide](docs/guide/security.md).

## Features

[Features & Presets](docs/guide/features.md) owns integration and tooling choices;
[CLI Reference](docs/reference/cli.md) lists commands. `afs` is the short alias
for `azure-functions-scaffold`.

## What You Get

The HTTP starter separates `app/functions/`, `app/services/`, `app/schemas/`
and `app/core/`, with `function_app.py`, settings examples, dependencies and tests.
See the [verified generated tree](docs/guide/project-structure.md#tree-view).

## Templates

The [Templates guide](docs/guide/templates.md) is the canonical catalog for
`http`, `timer`, `queue`, `blob`, `servicebus`, `eventhub`, `cosmosdb`, `durable`,
`ai` and `langgraph`, including commands and service requirements.
See [Getting Started](docs/guide/getting-started.md#validate-without-a-local-host)
for the published HTTP and timer test/import results; these do not certify
storage listeners or cloud execution. Authentication defaults can differ between
published output and `main`; see [generated-app security](docs/guide/security.md).

## Optional Features

See [Features & Presets](docs/guide/features.md). `--azd` generates `azure.yaml`
service configuration; provisioning files under `infra/` are user-provided.

## Expand Your Project

### Add a route

See [CLI Reference](docs/reference/cli.md#api-add-route) for lightweight route generation.

### Add a resource

See [CLI Reference](docs/reference/cli.md#api-add-resource) for CRUD resource generation.

### Add a function

See [Expanding Your Project](docs/guide/expanding.md) for adding a Blueprint and test.

### Add non-HTTP triggers

See the [expansion workflow and dry runs](docs/guide/expanding.md).
Upgrading the CLI does not update an existing project. Generate newer output into
a new directory and review the diff rather than overwrite your app; see
[upgrading or regenerating](docs/guide/security.md).

## Deploy

Follow [Deploy to Azure](docs/deployment.md) after local verification.
Do not commit `local.settings.json` or copy development secrets into deployment
configuration. Azure deployment and cloud authentication were not verified here.

## Documentation

- [Full documentation](https://yeongseon.dev/azure-functions-python/scaffold/)
- [Getting Started](docs/guide/getting-started.md)
- [CLI Reference](docs/reference/cli.md)
- [Project Structure](docs/guide/project-structure.md)
- [Templates](docs/guide/templates.md)
- [Troubleshooting](docs/guide/troubleshooting.md)

## Development

For source-checkout setup and repository checks, see [Contributing](CONTRIBUTING.md#local-development-quickstart).
These are separate from installing the published CLI and testing your generated app.
Use `make install`, `make doctor` (read-only), `make check-all`, `make docs` and
`make build`. For jobs with their own interpreter, `make install-ci PYTHON=python3.12`
installs the `dev` and `docs` extras there instead of creating the Hatch environment.

## Ecosystem

Part of the Azure Functions Python DX Toolkit. Scaffold owns generation, not
runtime behavior. The cookbook supplies runnable dogfood examples.

| Package | Role |
|---------|------|
| [azure-functions-openapi-python](https://github.com/yeongseon/azure-functions-openapi-python) | OpenAPI spec generation and Swagger UI |
| [azure-functions-validation-python](https://github.com/yeongseon/azure-functions-validation-python) | Request/response validation and serialization |
| [azure-functions-db-python](https://github.com/yeongseon/azure-functions-db-python) | SQLAlchemy-powered DB helpers: poll-based pseudo trigger and input/output/client injection |
| [azure-functions-langgraph-python](https://github.com/yeongseon/azure-functions-langgraph-python) | LangGraph deployment adapter for Azure Functions |
| **azure-functions-scaffold-python** | Project scaffolding CLI |
| [azure-functions-logging-python](https://github.com/yeongseon/azure-functions-logging-python) | Structured logging and observability |
| [azure-functions-doctor-python](https://github.com/yeongseon/azure-functions-doctor-python) | Pre-deploy diagnostic CLI |
| [azure-functions-cookbook-python](https://github.com/yeongseon/azure-functions-cookbook-python) | Runnable recipes exercising the toolkit |

## For AI Coding Assistants

See [llms.txt](llms.txt) for concise CLI context and [llms-full.txt](llms-full.txt)
for the complete command, option and workflow reference.
Check installed CLI help for version-specific options.

## Contributing

See [Contributing](CONTRIBUTING.md) for setup and the contribution workflow.
Newcomers are welcome: browse [good first issue](https://github.com/yeongseon/azure-functions-scaffold-python/labels/good%20first%20issue)
and [help wanted](https://github.com/yeongseon/azure-functions-scaffold-python/labels/help%20wanted),
or suggest a small documentation improvement even when those lists are empty.

## Disclaimer

This independent community project is not affiliated with, endorsed by, or
maintained by Microsoft. Azure and Azure Functions are Microsoft trademarks.

## License

[MIT](LICENSE)
