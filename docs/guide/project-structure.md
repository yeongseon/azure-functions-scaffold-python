# Project Structure

The CLI generates a clean, multi-layered directory structure based on the Azure Functions v2 Blueprint pattern. This approach separates framework concerns from your business logic, making the code testable and easy to maintain as it grows.

### Tree View

This abbreviated tree comes from PyPI 0.10.0 using
`afs api new my-api --python-version 3.11`. Package `__init__.py` files are
omitted here, not absent from the generated project. Git and CI were not enabled.

```text
my-api/
├── function_app.py          # Azure Functions v2 entrypoint — registers Blueprints
├── host.json                # Runtime configuration
├── local.settings.json.example  # Local environment template
├── pyproject.toml           # Dependencies and tooling config
├── requirements.txt         # Derived deployment dependencies
├── Makefile
├── README.md
├── .funcignore
├── .gitignore
├── app/
│   ├── core/
│   │   ├── config.py
│   │   └── logging.py       # Structured JSON logging configuration
│   ├── dependencies/
│   │   └── __init__.py
│   ├── functions/
│   │   ├── health.py        # Health check HTTP trigger (Blueprint)
│   │   └── webhooks.py      # Webhook HTTP trigger (Blueprint)
│   ├── schemas/
│   │   ├── health.py        # Health response model
│   │   └── webhooks.py      # Webhook request/response models
│   └── services/
│       ├── health_service.py   # Health check business logic
│       └── webhook_service.py  # Webhook business logic
└── tests/
    ├── test_health.py       # Pytest suite for health endpoint
    └── test_webhooks.py     # Pytest suite for webhooks endpoint
```

### Template and preset differences

Real projects were generated for **http, timer, queue, blob, servicebus,
eventhub, cosmosdb, durable and ai**, each with minimal, standard and strict.
All used PyPI 0.10.0 and target Python 3.11. This is a generation inventory, not
proof that every service-backed worker was run against a host or Azure.

| Output | HTTP | Other eight Blueprint templates |
|---|---|---|
| Entry and runtime files | `function_app.py`, `host.json`, `local.settings.json.example` | Same |
| Packaging | `pyproject.toml`, `requirements.txt` | Same |
| Developer files | `README.md`, `Makefile`, `.gitignore`, `.funcignore` | Same |
| Core | `config.py`, `logging.py`, `__init__.py` | `logging.py`, `__init__.py`; no `config.py` |
| Dependencies layer | `app/dependencies/__init__.py` | Not generated |
| Schemas | `health.py`, `webhooks.py`, `__init__.py` | Not generated |
| Functions/services | Health + webhook modules | One template-named function and one service; see [Generated Output](generated-output.md#per-template-generated-files) |
| Tests | Two tests with standard/strict | One test with standard/strict |

| Preset | HTTP files | Other Blueprint files | Dev extras | Layout consequence |
|---|---:|---:|---|---|
| minimal | 23 | 16 | None | No `tests/`; application layers remain |
| standard | 25 | 17 | pytest, Ruff | Generated test files present |
| strict | 25 | 17 | pytest, Ruff, mypy | Same paths as standard; adds type-check settings |

Counts include hidden files and package initializers, exclude local environment,
caches and settings created after generation, and assume no optional CI/azd
files. **Minimal is not a single-file starter.** Feature flags can change
imports and dependencies without changing these counts.

### Configuration files have different owners

- CLI options select template, tooling and optional integrations **at generation
  time**. They are not settings automatically re-read by the deployed app.
- `host.json` is read by the Functions host. The generated default HTTP prefix is
  `api`; see the [known Swagger prefix defect](getting-started.md#api-documentation-urls).
- `local.settings.json.example` is a committed example. Your ignored
  `local.settings.json` supplies local host values; it is not production config.
- `app/core/config.py` exists in HTTP output only. Do not assume workers have it.
- `requirements.txt` is generated from runtime dependencies in `pyproject.toml`;
  it already exists and should not be replaced with a shorter handwritten list.

### Layer Responsibilities

*   **Trigger (Functions)**: Thin entry points that handle input parsing and output formatting.
*   **Service (Business Logic)**: Pure Python functions or classes independent of Azure's SDK.
*   **Schema (Data Models)**: Pydantic or basic Python models defining the API contract.
*   **Core (Cross-cutting)**: Shared configurations like structured logging or custom exception handlers.

### Why this structure?

Traditional Azure Functions often mix trigger logic with business rules. By using this scaffold:

1.  **Testability**: You can test services without mocking the complex `HttpRequest` or `HttpResponse` objects.
2.  **Scalability**: Adding a new endpoint doesn't clutter `function_app.py`. Instead, you create a new Blueprint in `app/functions/` and register it once.
3.  **Consistency**: Every project in your organization follows the same predictable pattern.

### Separation in Action

The trigger receives the request, calls a service, and returns the response. This pattern keeps the function logic minimal.

```python
# app/functions/health.py (simplified)
from __future__ import annotations

import json
import logging

import azure.functions as func

from app.services.health_service import check_health

health_blueprint = func.Blueprint()


@health_blueprint.route(route="health", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
def health(req: func.HttpRequest) -> func.HttpResponse:
    result = check_health()
    return func.HttpResponse(
        body=json.dumps(result),
        mimetype="application/json",
        status_code=200,
    )
```

### Blueprint Registration

The main `function_app.py` acts as a coordinator. It imports and registers Blueprints from the `app/functions/` directory.

```python
# function_app.py (simplified)
import azure.functions as func

from app.core.logging import configure_logging
from app.functions.health import health_blueprint
from app.functions.webhooks import webhooks_blueprint

configure_logging()

app = func.FunctionApp()
app.register_functions(health_blueprint)
app.register_functions(webhooks_blueprint)
```

### What's Next?

Learn about the available [Templates](templates.md) for various trigger types.
