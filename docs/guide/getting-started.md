---
description: Install the published Azure Functions Scaffold CLI, generate an HTTP starter, install its dependencies, and verify the first local request.
---

# Getting Started

> New here? See [Why `afs new` instead of `func init`?](https://github.com/yeongseon/azure-functions-scaffold-python/blob/main/README.md#why-afs-new-instead-of-func-init) in the README for context on how this scaffolder differs from Azure Functions Core Tools.

Install the published CLI, choose the HTTP starter, generate it, and make your
first local request. No Azure account or paid service is needed for this path.

!!! note "Verified package and runtime"
    This flow was run with PyPI **azure-functions-scaffold 0.9.1**, Python 3.11,
    and Core Tools 4.8.0. Repository `main` contains unreleased template changes;
    installing from PyPI does not include them. Use a supported Python interpreter:
    Python 3.10 resolves an older release instead of 0.9.1.

### Prerequisites

Ensure you have the following tools installed:

*   **Python 3.11–3.14**: This walkthrough explicitly targets 3.11. Match the
    generated target to the interpreter you use to install and run the project.
*   **pip**: Python package manager.
*   **Azure Functions Core Tools v4**: Required for the local host (`func`).
    [Install Core Tools](https://learn.microsoft.com/azure/azure-functions/functions-run-local).
    Installing the Python package does not install Core Tools.

### Installation

Create an isolated environment outside your future project. On Linux/macOS:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install azure-functions-scaffold
```

On Windows, use an installed supported Python interpreter and activate the
environment with `.venv\Scripts\Activate.ps1` in PowerShell instead.
Check the installed command surface before selecting options:

```bash
afs api new --help
afs advanced new --help
```

### Create Your First Project

Choose `afs api new` (also available as `afs new`) for an HTTP project with
OpenAPI, validation, Doctor and strict tooling. Choose
`afs advanced new` for a smaller feature set or a different preset; see the
[template and preset comparison](templates.md#template-and-preset-comparison).

```bash
afs api new my-api --python-version 3.11
```

The CLI reports template `http`, preset `strict`, Python `3.11`, and features
`openapi, validation, doctor`. It writes a project directory; it does **not**
install that project's dependencies, create local settings, or start a host.
See the [real generated tree](project-structure.md#tree-view).

`--preset` and feature-selection flags belong to `afs advanced new`, not
`afs api new`. Git initialization and GitHub Actions are opt-in, not implied by
the strict preset. Avoid `--overwrite` for a first project: it replaces an
existing target directory.

### Run Locally

Install dependencies into the active environment:

```bash
cd my-api
python -m pip install -e '.[dev]'
python -m pytest -q
```

Create `local.settings.json` in `my-api/` with this content for the **HTTP health
check only**:

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "",
    "FUNCTIONS_WORKER_RUNTIME": "python"
  }
}
```

The HTTP-only check was verified with empty storage, without an emulator or
cloud connection. The generated `local.settings.json.example` instead selects
Azurite (`UseDevelopmentStorage=true`): if you keep that value, start your local
Azurite installation before the host. Worker templates have different service
requirements; do not copy this HTTP-only settings file into them.

Do not commit `local.settings.json`. The webhook signing secret is deliberately
absent here: this first request exercises health, not the webhook. See
[security](security.md#local-settings-secrets-and-identity) before adding secrets.

From the generated project root, with the environment still active:

```bash
func start
```

Wait for the host to list `health` at `http://localhost:7071/api/health`.
If `func` is unavailable, you can generate and install the project, but cannot
verify host startup or an HTTP response until Core Tools is installed. A Python
import or unit test is not a substitute for that runtime check.

### Test the Endpoint

Once the local runtime is ready, use `curl` to test the default HTTP trigger.
Keep the host running and open a second terminal:

```bash
curl "http://localhost:7071/api/health"
```

The verified response is HTTP **200**, with `Content-Type: application/json`:

```json
{"status": "ok"}
```

The fresh verification run used `func start --port 7097` and requested
`http://localhost:7097/api/health` to avoid another local host. The unmodified
default is port 7071. Stop the host with Ctrl+C when finished.

!!! warning "Local success is not deployment security"
    Core Tools does not enforce function keys by default. Published 0.9.1 exposes
    health and optional docs anonymously; webhook execution declares FUNCTION
    and also checks an HMAC signature. Neither strict tooling nor a successful
    health response makes the application production-secure.

### Validate without a local host

The commands above install the generated project's development dependencies and
run its own tests. A fresh PyPI 0.9.1 generation on Python 3.11.15 reported:

```text
HTTP starter: 10 passed in 0.20s
Timer starter: 1 passed in 0.07s
```

Both generated `function_app.py` modules also imported successfully after
dependency installation. The timer check used
`afs worker timer my-job --python-version 3.11`, then installed `'.[dev]'` and
ran pytest in `my-job/`.
This verifies generated code and unit behavior, not a timer firing, storage
listeners or Azure execution. No Azure resources were created.

### API documentation URLs

Published 0.9.1 generates `/api/docs`, `/api/openapi.json` and
`/api/openapi.yaml` as explicit routes in `function_app.py`. All returned HTTP
200 in the fresh verification run on port 7097, as did health. The generated
Swagger page hard-codes `/api/openapi.json`: keep the default `api` prefix for
this published walkthrough. Endpoint availability does not certify the full
Swagger interaction or every operation in the schema.

Repository `main` instead uses `register_openapi_routes` and derives the Swagger
spec URL from `host.json`'s route prefix. That generated behavior is unreleased,
not part of the PyPI 0.9.1 verification above.

### What's Next?

Learn how the code is organized in the [Project Structure](project-structure.md) guide.

- Compare [Templates](templates.md) and [Features & Presets](features.md).
- Diagnose startup failures in [Troubleshooting](troubleshooting.md).
- Use [Deploy to Azure](../deployment.md) as the canonical deployment guide after
  local verification. Cloud deployment was not performed for this walkthrough.
