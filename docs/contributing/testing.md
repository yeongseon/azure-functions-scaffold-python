# Testing Guide

All changes to azure-functions-scaffold-python must include tests. We aim for high reliability and 95% or greater test coverage.

## Running Tests

To execute the full test suite:
```bash
make test
```

To run tests with a detailed coverage report:
```bash
make cov
```

To run a specific test file or function:
```bash
hatch run pytest tests/test_cli.py
hatch run pytest tests/test_cli.py::test_templates_command_lists_available_templates
```

## Test Structure

The canonical, path-checked map of test levels (CLI behavior, template rendering, generated-project
contract, local host, Azure E2E) is in the [Test Suite Guide](../testing.md#test-structure). The files
most contributors touch:

| File | Description |
| :--- | :--- |
| `tests/test_cli.py`, `tests/test_cli_intents.py` | CLI command tests using Typer `CliRunner` |
| `tests/test_scaffolder.py` | Project generation logic with the `tmp_path` fixture |
| `tests/test_generator.py` | Adding functions and resources to existing projects |
| `tests/test_generated_projects.py` | Generated projects installed and checked in isolated virtual environments |

## Test Patterns

### CLI Tests

We use `typer.testing.CliRunner` to test the command-line interface.

- **Success paths:** Verify the command exits with code 0 and provides the expected output message.
- **Error paths:** Verify the command exits with code 1 or 2 for invalid arguments or execution errors.
- **Interactive mode:** Use the `input` parameter in `runner.invoke` to simulate user responses for CLI prompts.

```python
from typer.testing import CliRunner
from azure_functions_scaffold.cli import app

runner = CliRunner()

    def test_new_command_creates_project(tmp_path):
    result = runner.invoke(app, ["new", "my-api", "--destination", str(tmp_path)])
    assert result.exit_code == 0
```

### Scaffolder Tests

These tests focus on the core project creation logic. Use the `tmp_path` fixture to create a temporary directory for each test run.

- **Trigger types:** Verify that all supported triggers (HTTP, Timer, Queue, etc.) generate correct file structures.
- **Naming validation:** Ensure the scaffolder rejects invalid project names or function names.
- **Presets:** Test the resolution of project presets to ensure they include the correct dependencies.

### Generator Tests

These tests ensure new functions can be added to existing projects without breaking them.

- **Function addition:** Verify that adding a second or third function correctly updates the project's file structure.
- **Validation:** Test that adding a duplicate function name fails gracefully.
- **Error handling:** Test the behavior when the target project directory is missing or invalid.

## Coverage Configuration

The project is configured to track:
- All source files in `src/azure_functions_scaffold/`.
- Branch coverage for conditional logic.
- Exclusions for boilerplate code that does not require testing.

A minimum coverage of **95%** is required. PRs that drop the coverage below this threshold will fail CI checks.

## Writing New Tests

- Place tests in the `tests/` directory.
- Follow the `test_<module>.py` naming convention.
- Include both success and error paths (edge cases).
- Use descriptive function names like `test_scaffolder_fails_on_duplicate_name`.

When a test name alone does not explain a recovery, ownership, or generated-app
integrity invariant, add a concise one-line English docstring stating the
protected condition. For example, distinguish a rendering failure that leaves
the original target untouched from a restoration failure that must retain the
only surviving backup and report its location. Explain a filesystem-failure
mock's ordering or an unusual expected result with one nearby inline comment
only when needed. Prefer renaming vague tests; leave clearly named list, CLI,
and validation tests uncluttered. This is not a comment-per-test requirement or
a new lint rule, and readability edits must preserve fixtures, mock sequences,
assertions, and generated output.

## CI Matrix

Each pull request is tested against a matrix of environments to ensure broad compatibility:

- **OS:** `ubuntu-latest`
- **Python versions:** 3.11, 3.12, 3.13, 3.14 (all required)

## Generated-project smoke tests

`tests/test_generated_projects.py` is the single definition of the generated-project gate. For every registered template, for each `--with-*` feature combination of the `http` template, and for the `afs new` project after `afs api add` / `afs advanced add`, it scaffolds the project, installs it into its own virtual environment (so a dependency the project does not declare fails), runs the project's own `make check-all` (Ruff, mypy, pytest), requires at least one executed test and none skipped, and runs Doctor's required (`--profile minimal`) rules. This catches template-level breakage that unit tests cannot - for example, a marker-string drift between `generator.py` constants and template comments. The required `test` job runs it on every supported Python.

The `templates-smoke.yml` workflow runs the same node ids as parallel matrix cells: one per template on Python 3.11 and 3.12, one per feature combination and one for the add commands on Python 3.12. It runs daily and when a pull request or a push to `main` changes the templates, the scaffolder or the lane. Each cell uploads its JUnit report, a cell that executes no test fails, and no step tolerates a non-zero pytest exit status.

### Known gap: LangGraph template and Doctor's required profile

Every generated project runs Doctor's required (`--profile minimal`) rules, except the `langgraph`
template when the installed Doctor is older than 0.23.2 (`DOCTOR_GAP` and
`DOCTOR_CARRIES_DIAGNOSTIC_FIXES` in `tests/test_generated_projects.py` and `tests/doctor_version.py`).
With such a Doctor, a green generated-project suite does **not** show that Doctor's required
diagnostics pass for a generated LangGraph project.

The generated project exports `func_app = lg_app.function_app`. Doctor 0.23.1 reports
`programming_model=unknown` for it, fails `check_programming_model_v2`, and evaluates one rule instead
of the required set (azure-functions-doctor-python#590). Doctor 0.23.2 classifies the project and
evaluates the required set. The exemption is narrow and strict: below 0.23.2 the test
`test_langgraph_doctor_required_profile` is a strict xfail, so it fails if an older Doctor starts passing;
from 0.23.2 the same test is a plain assertion and the template runs the required profile.
The same version gate expects `check_decorator_order` to be `skip` from 0.23.2 (the generated project does
not declare `azure-functions-validation`) and `pass` before it.

Local equivalent (one template; `--no-cov` because a single node cannot reach the coverage threshold):

```bash
pytest --no-cov "tests/test_generated_projects.py::test_generated_project_passes_in_isolated_venv[http]"
```

## Azure End-to-End Tests

The `.github/workflows/e2e-azure.yml` workflow generates a scaffolded project, deploys it to Azure, and validates HTTP endpoints against a real Function App.

### Workflow

- **File**: `.github/workflows/e2e-azure.yml`
- **Trigger**: Manual (`workflow_dispatch`) or reusable (`workflow_call` from the publish workflow)
- **GitHub environment**: `azure-e2e` on both the deployment and cleanup jobs
- **Infrastructure**: Azure Consumption plan, `koreacentral` region (`AZURE_LOCATION` variable)
- **Cleanup**: Resource group deleted immediately after tests (`if: always()`)

### Required inputs

The e2e tests never skip: a missing input fails the run, so a misconfigured run cannot pass without exercising anything.

- `E2E_SCAFFOLDED_DIR`: directory of a project generated by `azure-functions-scaffold new` (the `scaffolded` tests).
- `E2E_BASE_URL`: base URL of the deployed Function App (the health test).

`make e2e-azure` needs both exported. `make e2e-local` sets only `E2E_BASE_URL=http://localhost:7071`, so export `E2E_SCAFFOLDED_DIR` as well.

### Required Secrets & Variables

The Azure OIDC secrets (`AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, and `AZURE_SUBSCRIPTION_ID`) are provided as repository-level secrets, matching the sibling `azure-functions-*` repositories. `AZURE_LOCATION` is read from the `vars` context with a fallback to `koreacentral`.

| Name | Type | Description |
| --- | --- | --- |
| `AZURE_CLIENT_ID` | Secret | App Registration Client ID (OIDC) |
| `AZURE_TENANT_ID` | Secret | Azure Tenant ID |
| `AZURE_SUBSCRIPTION_ID` | Secret | Azure Subscription ID |
| `AZURE_LOCATION` | Variable | Azure region (default: `koreacentral`) |

### Federated Credential (OIDC) Setup

Azure login uses [GitHub OIDC](https://docs.github.com/en/actions/deployment/security-hardening-your-deployments/about-security-hardening-with-openid-connect) to exchange a short-lived token with the Azure AD app registration referenced by `AZURE_CLIENT_ID`. The app registration must have a federated credential whose **subject claim matches exactly** the value GitHub presents.

For this workflow, the expected subject is:

```text
repo:yeongseon/azure-functions-scaffold-python:environment:azure-e2e
```

The subject is composed of `repo:<owner>/<repo>:environment:<environment_name>`, where:

- `<owner>/<repo>` is the GitHub repository slug (`github.repository`). Not the PyPI package name (`azure-functions-scaffold-python`) or the Python import name (`azure_functions_scaffold`).
- `<environment_name>` is the GitHub environment declared by both jobs: `azure-e2e`.

The match is **case-sensitive** and exact. Renaming the GitHub owner, repository, or environment requires updating the federated credential in Azure to match the new subject; otherwise Azure login fails with `AADSTS700213`.

#### Why an environment-based subject?

Both jobs declare `environment: azure-e2e`, so GitHub mints the same stable environment-based subject for tag publication, reusable workflow calls, and manual dispatches from any ref. Configure the GitHub environment with any required reviewers or wait timers, and configure the Azure app registration with the matching environment-scoped federated credential. The deployment and cleanup jobs must remain aligned so cleanup can authenticate after every run.

Reference:

- Azure docs: [Configure a federated identity credential on an app](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust?pivots=identity-wif-apps-methods-azp).

### Troubleshooting Azure E2E

#### `AADSTS700213: No matching federated identity record found`

The OIDC subject GitHub presented does not match any federated credential on the Azure AD app registration behind `AZURE_CLIENT_ID`. Typical causes:

1. The repository was renamed (for example, the toolkit-wide `-python` suffix migration) and the federated credential still references the old subject.
2. The federated credential still references a ref-based subject instead of the workflow's `environment:azure-e2e` subject.
3. A different app registration is configured in the repository secrets than the one carrying the federated credential.
4. The GitHub environment was renamed without updating the federated credential.

To recover:

1. Confirm which Azure AD app registration is referenced by the repository's `AZURE_CLIENT_ID` value.
2. On that app registration, add or update a federated credential with subject `repo:yeongseon/azure-functions-scaffold-python:environment:azure-e2e`, issuer `https://token.actions.githubusercontent.com`, and audience `api://AzureADTokenExchange`.
3. Re-run `e2e-azure` via `workflow_dispatch` and confirm the `Azure login (OIDC)` step succeeds.

## Troubleshooting

- **Temporary files:** If a test fails, `tmp_path` is automatically cleaned up. To inspect generated files, you can print the path during a local run.
- **Template rendering:** Use `pytest -s` to see output if you suspect a Jinja2 rendering error.
- **Imports:** Ensure you are running tests via `make test` or `hatch run pytest` to correctly set the Python path for the `src` directory.
