---
description: Generate modular Azure Functions Python v2 projects with the afs CLI, then install dependencies and run a local HTTP starter.
---

# Azure Functions Scaffold

Generate an Azure Functions Python v2 starter, then run your first HTTP request.

`azure-functions-scaffold` gives you a clean, modular starting point with
opinionated defaults, optional feature integrations, and predictable structure.
Use the short alias `afs` or the full command name interchangeably.

## The 5-Second Rule

After [installing the published CLI](guide/getting-started.md#installation),
choose the HTTP starter:

```bash
afs api new my-api --python-version 3.11
```

This selects HTTP + strict tooling + OpenAPI, validation and Doctor. It generates
files; it does not install dependencies, configure secrets or start the runtime.
The [Getting Started](guide/getting-started.md) path covers every step:

**Install → CLI help → choose template → generate → install dependencies →
local settings → `func start` → first HTTP response.**

!!! note "Published-package walkthrough"
    Verified against PyPI 0.10.0 with Python 3.11 and Core Tools 4.17.0 (linux-arm64,
    with an unofficial worker-module overlay). Repository
    `main` includes unreleased template changes; generated output depends on the
    installed version. No Azure resource or paid API was used for this check.

## Why Teams Use It

- Start fast without copy-pasting old repos.
- Keep function projects consistent across engineers.
- Separate triggers, services, schemas, and runtime setup from day one.
- Add more triggers later using a safe, repeatable command.

!!! note "Scope"
    This tool scaffolds Azure Functions Python v2 projects. It does not replace
    Azure Functions runtime tools or hosting services.

## Feature Overview

### Commands

- `afs new <name>` creates a new project.
- `afs api add <name>` adds an HTTP function module to an existing project.
- `afs advanced add <trigger> <name>` adds a non-HTTP function module to an existing project.
- `afs templates` lists built-in templates.
- `afs presets` lists quality/tooling presets.

### Templates

- `http`
- `timer`
- `queue`
- `blob`
- `servicebus`

### Presets

- `minimal`: no extra quality tooling
- `standard`: Ruff + pytest (`afs advanced new` default)
- `strict`: Ruff + mypy + pytest (`afs api new` / `afs new`)

### Optional Feature Flags

- `--with-openapi`: OpenAPI routes and Swagger UI for HTTP projects
- `--with-validation`: request/response model validation for HTTP projects
- `--with-doctor`: adds `azure-functions-doctor` integration and command target

## What You Get in a New Project

HTTP API starter layout (other templates differ):

```text
my-api/
|- function_app.py
|- host.json
|- local.settings.json.example
|- pyproject.toml
|- requirements.txt
|- Makefile
|- app/
|  |- core/
|  |- functions/
|  |- services/
|  `- schemas/
`- tests/
```

Design goals of this layout:

- keep trigger wiring in `app/functions/`
- keep business logic in `app/services/`
- keep contracts in `app/schemas/`
- keep runtime utilities in `app/core/`
- keep behavior verifiable in `tests/`

## Quick Start Flow

Follow the [complete quickstart](guide/getting-started.md), including the
HTTP-only local settings file. The verified first health response is HTTP 200:

```json
{"status": "ok"}
```

Core Tools is required to serve HTTP; an import or generated test does not prove
host startup. [Troubleshooting](guide/troubleshooting.md) covers failures.

## Common Command Patterns

Use the [template comparison](guide/templates.md#template-and-preset-comparison)
to choose a trigger, and the [CLI reference](reference/cli.md) for options.
Presets select development tooling, not Azure resources or deployment security.

!!! tip "Safe rollout"
    Use `--dry-run` in CI or automation to validate planned output before
    writing files.

## Choose Your Path

- New to the scaffold?
  Start with [Getting Started](guide/getting-started.md).
- Deciding flags and presets?
  Read [Configuration](guide/configuration.md).
- Need end-to-end samples?
  Use [HTTP API](examples/http_api.md), [Timer Job](examples/timer_job.md), and
  [Full Stack](examples/full_stack.md) examples.
- Integrating programmatically?
  See [API Reference](reference/api.md).

## Operational Notes

- Project names must start with an alphanumeric character and can include
  alphanumerics, `_`, and `-`.
- `afs api add` and `afs advanced add` must point to a valid scaffold project root.
- Local execution and publish flows use Azure Functions Core Tools (`func`).

## Keep Reading

- [Introduction](guide/index.md)
- [Templates](guide/templates.md)
- [Features and Presets](guide/features.md)
- [Troubleshooting](guide/troubleshooting.md)
- [FAQ](faq.md)
