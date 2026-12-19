# Contributing Guide

We welcome contributions to the `azure-functions-scaffold` project.


## Contributor-reserved issues

Issues labeled `good first issue` or `help wanted`, and issues assigned to or actively claimed by an external contributor, are **reserved for outside human-led contributors** (including code prepared with AI tools under a contributor's direction and review).

- You may start an **unclaimed** issue and submit a PR without advance maintainer approval or GitHub Assignee permission. First check the issue, Assignees, discussion and open PRs. A comment expressing interest is encouraged but optional; coordinate rather than duplicate someone else's work.
- The owner, maintainer-operated coding agents, and automated backlog-clearing jobs must not take these issues away, implement competing solutions, silently change their labels/scope or close them. A generic instruction to clear the backlog is **not** an exception.
- Maintainers are available to answer questions, confirm assignments, run protected verification, review and merge contributor PRs. They may change a reservation only through a **documented, issue-specific decision**, after coordinating any active contributor handoff; claims are not automatically expired.
- See [AGENTS.md — Contributor-reserved issues](AGENTS.md#contributor-reserved-issues) for the full owner/agent workflow. Required CI, review and release rules remain unchanged.

### Small docs-only corrections vs. changes that need an issue

**Decision:** A small, self-contained docs-only correction (such as a typo, broken link, or stale example in `README.md` or `docs/`) **may go straight to a pull request** without opening an issue first, provided it does not overlap an existing open issue, claimed work, or open PR. Changes that alter CLI behavior, generated project templates, or public contracts still start with an issue.

**Minimal steps for a direct docs-only PR:**

1. Search all open issues (including `good first issue`, `help wanted`, assigned, and claimed issues) and open PRs so any overlapping, reserved, or in-progress work stays discoverable and is not duplicated.
2. Branch from `main` with a `docs/` prefix (for example, `docs/fix-readme-typo`).
3. Make the focused edit and verify formatting or links locally (for example, `git diff --check`).
4. Open the PR with a `docs:` title, fill in `.github/PULL_REQUEST_TEMPLATE.md`, and put `None` (or the existing issue number if one exists) under `## Related Issues`.

**Walkthroughs:**

- **Trivial correction (straight to PR):** You spot a typo in `README.md`. Confirm no open issue or PR already covers that section, create `docs/fix-readme-typo` from `main`, fix the typo, and open a PR titled `docs(readme): fix typo in quickstart` with `git diff --check` noted under `## Validation` and `None` under `## Related Issues`.
- **Change requiring an issue first:** You want to change a Jinja template under `src/azure_functions_scaffold/templates/` so newly generated projects use a different default. Open (or claim) an issue first so scope, compatibility, and golden-fixture impact are visible before coding, run the relevant checks (`make test`, `make lint`, `make typecheck`), and link `Closes #<issue>` in the PR body.

## Local development quickstart

Local development requires Python 3.11 through 3.14, matching the
`requires-python = ">=3.11,<3.15"` range in `pyproject.toml`. No Azure account,
Azure Functions Core Tools, Azurite, or Docker is required for the standard
repository checks.

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) first. The
Makefile uses it to create the local virtual environment and install Hatch, and
Hatch then uses its uv installer to create the Python 3.11 development
environment. uv does not download an interpreter here: `make bootstrap` needs a
Python on `PATH` (set `PYTHON=python3.12` to choose the one that builds `.venv`;
the Hatch environment stays on Python 3.11). A checkout that already has
`.venv/bin/hatch` needs no uv for routine targets.

From a clone of this repository, bootstrap the `.venv` and Hatch environment:

```bash
make install
```

The `install` target creates the local virtual environment, installs Hatch,
creates the Hatch environment, and installs the pre-commit hook. Then run the
standard verification commands:

```bash
make test
make lint
make typecheck
make build
```

The Makefile needs a POSIX `make` and shell, so these commands work on Linux,
macOS and WSL 2 (recommended on Windows; clone inside the Linux filesystem). In
native PowerShell, `make` and `.venv/bin/hatch` are not available. Install uv,
then create the environment and run the Hatch scripts the `make` targets wrap
(they are defined in `pyproject.toml`) yourself:

```powershell
uv venv --no-python-downloads --python 3.11 .venv
uv pip install --python .venv\Scripts\python.exe hatch
.venv\Scripts\hatch.exe env create
.venv\Scripts\hatch.exe run lint
```

The native PowerShell sequence has not been run end to end; WSL 2 is the
supported route on Windows.

Generated projects are separate: they keep their own `requirements.txt`, pip
instructions and Makefile, and this repository's uv setup does not change them.

## Branch Strategy

Use GitHub Flow and branch from `main`.

Recommended branch prefixes:

- `feat/` for new features
- `fix/` for bug fixes
- `docs/` for documentation-only changes
- `chore/` for tooling and maintenance
- `ci/` for workflow updates

## PR review outcomes

Use the same decision labels for every PR, whether human-authored or AI-assisted:

- **`APPROVE`** a reviewed, non-blocking change; optional suggestions can accompany approval instead of delaying it.
- **`REQUEST_CHANGES`** for an actionable must-fix defect, with the affected code and required correction clearly identified.
- **`COMMENT`** when asking a question or when a review is not yet decisive. The author cannot approve their own PR; never imply an AI review is an independent human approval.
- Code approval and GitHub Actions **run approval** are separate. `action_required`, pending, failed or stale required CI checks do not permit merge, even if a code review is approved. Confirm final-head CI, resolved blocking findings, applicable independent/security/integration requirements and the maintainer's merge decision before merging.

See [AGENTS.md — PR review outcomes](AGENTS.md#pr-review-outcomes-common-decision-rules). Existing repository-specific branch, release, security and required-review safeguards continue to apply.

## Pull Request Review and Merge Policy

Every contribution follows the same review and merge process regardless
of human or AI implementation (OpenCode, Codex, Claude Code, ChatGPT,
Copilot, etc.). No reviewer tool is a prerequisite.

- Explain scope, relevant issue, tests, affected docs, and any checks not run.
- Treat **required GitHub CI checks** at the final PR head as authoritative.
  Local `make check-all` is recommended but not a separate mandatory gate;
  no assumption is made about CI runner hosting.
- Review correctness, tests, compatibility, safety and maintainability.
  Oracle, Copilot and agent-review outputs are advisory only.
- Address blocking findings and have the responsible maintainer decide on
  merge after verifying CI and relevant Azure integration/release evidence.
  Keep independent review of secrets, write permissions and publishing.

## Development Workflow

1. Create a branch from `main`.
   ```bash
   git checkout main
   git pull origin main
   git checkout -b feat/your-feature-name
   ```
2. Write code and tests.
3. Run the local quality gate when practical; required GitHub CI is authoritative.
   ```bash
   make check-all
   ```
4. Push and create a pull request.
   ```bash
   git push origin feat/your-feature-name
   ```

## Project Commands

```bash
make format      # Format code with ruff
make lint        # Lint with ruff
make typecheck   # Type check with mypy
make test        # Run tests
make cov         # Run tests with coverage
make check-all   # Run the full local gate
make doctor      # Report missing required tools (read-only)
```

The minimal generated HTTP project is pinned by `tests/fixtures/golden_http_minimal.json`.
After an intentional template change, refresh it with
`UPDATE_GOLDEN=1 pytest tests/test_golden_http_minimal.py --no-cov`, review the fixture diff, and
rerun the test without the variable.

Before opening a PR, run `ruff format --check <changed-python-files>` (or
`ruff format <changed-python-files>` to fix them). `make format-check` checks
`src` and `tests` without changing files. CI checks those same trees and also
reports formatting failures on changed Python files in a dedicated step.

## GitHub Actions Pinning

All external `uses:` references in `.github/workflows/` MUST pin to a
full 40-character commit SHA with a trailing comment documenting the
released version or channel. Example:

```yaml
- uses: actions/checkout@de0fac2e4500dabe0009e67214ff5f5447ce83dd # v6
```

This applies to first-party (`actions/*`, `github/*`, `azure/*`) and
third-party Actions alike.

**Rationale.** Mutable tags (including immutable-looking version tags
like `@v6.0.1`) can be retroactively moved by an attacker who gains
write access to the upstream repository. The
[`tj-actions/changed-files` compromise (CVE-2025-30066, March 2025)](https://github.com/advisories/GHSA-mrrh-fwg8-r2c3)
demonstrated this exact failure mode: ~23,000 repositories had their CI
secrets exfiltrated, and only workflows that pinned to a commit SHA were
safe. GitHub's own guidance now identifies SHA pinning as
[the only way to use an Action as an immutable release](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions#using-third-party-actions),
and OpenSSF Scorecard's
[`Pinned-Dependencies` check](https://github.com/ossf/scorecard/blob/main/docs/checks.md#pinned-dependencies)
flags anything weaker as Medium-risk.

Dependabot updates SHA-pinned references on the configured schedule and
keeps the trailing version comment in sync, so the human-readable
context never drifts from the pinned commit.

**Approved exceptions.** The following mutable refs are the only ones
permitted in this repository and are flagged with an inline comment at
the call site:

- `pypa/gh-action-pypi-publish@release/v1` — PyPA-maintained stable
  release channel; this pinning style is explicitly recommended upstream.
- Local composite actions (`uses: ./...`) — versioned with the repo.

When adding a new external Action, resolve the SHA with
`git ls-remote <repo-url> 'refs/tags/<tag>^{}'`. The trailing `^{}`
**dereferences** the ref to its target commit; without it, an
*annotated* tag returns the tag-object SHA instead of the commit SHA,
and the tag-object SHA is **not** a valid `uses:` target.

```bash
# Annotated tag — the two forms return *different* SHAs:
git ls-remote https://github.com/Azure/login 'refs/tags/v3.0.0' 'refs/tags/v3.0.0^{}'
# 93381592...   refs/tags/v3.0.0       <- tag object, do NOT pin to this
# 532459ea...   refs/tags/v3.0.0^{}    <- commit, pin to this one

# Lightweight tag — only the non-deref form returns a row, and it is
# already the commit SHA. Always include the `^{}` form anyway so the
# same command works for both tag types:
git ls-remote https://github.com/actions/setup-python 'refs/tags/v6' 'refs/tags/v6^{}'
```

Single-quote the `refs/...^{}` argument so the `{}` and `^` are not
interpreted by your shell (notably zsh with `EXTENDED_GLOB`).

## Comments and Docstrings

Ruff (`line-length = 100`) and `ruff format` settle *formatting*. This section is the single
contributor-facing rule for *what to write*, for the Python in `src/azure_functions_scaffold/`, for the
Jinja templates under `src/azure_functions_scaffold/templates/`, and for tests. Write English only.

**Generator and CLI code (`*.py`)**

- Public callables (the CLI commands, `scaffold_project`, the `generator` entry points) get a docstring
  with a one-line summary. Add parameter, return, or raised-error detail only where the contract is not
  obvious from the signature.
- Use a short `#` comment for the *why* behind an invariant: rollback and backup ordering, containment of
  writes to the project root, line-based edits that preserve a user's formatting, and compatibility
  with older generated output. Cite the issue number (`#409`) when a past defect explains it.
- Do not narrate obvious code, and do not add docstrings to every private helper.

**Jinja templates (`*.j2`) and generated projects**

- A comment inside a template becomes part of every generated project. Keep it only if it helps the
  person who owns that project, and write it for them. Explain a surprising rendering decision in a
  Jinja comment (`{# ... #}`), which does not appear in the generated file.
- Some strings in templates are **contracts, not comments**. The marker comments
  `# azure-functions-scaffold: function imports` and `# azure-functions-scaffold: function registrations`
  in `function_app.py.j2` are located by the generator (`FUNCTION_IMPORT_MARKER` and
  `FUNCTION_REGISTRATION_MARKER`, plus their legacy `-python` forms). Never reword or remove them
  as "cleanup".
- **Starter placeholders are intentional.** `TODO: implement {{ route_name }}` in the generated HTTP
  handler (`partials/functions/http_module.py.j2`, `partials/route_blueprint.py.j2`) is the user-facing
  response body the generated test asserts on (`http_test.py.j2`, `route_test.py.j2`). It marks code for
  the *user* to write; it is not a developer TODO or dead code. Changing the string requires changing
  its paired test stub in the same commit and is a change to generated output (see Breaking-change
  classification below). `tests/test_template_placeholders.py` keeps each pair in step.
- A real developer TODO in generator code is tracked as an issue, not left in the source.

**Tests**: follow the test-comment guidance in
[`docs/contributing/testing.md`](docs/contributing/testing.md#writing-new-tests); a descriptive test
name is the default and a one-line docstring is for a non-obvious protected invariant.

No docstring quota and no new lint rule apply. Keep the existing Ruff and pre-commit defaults, and do
not reformat files only to apply this guidance; touch a comment when you touch the code it describes.

## Example Coverage Policy

Examples are part of the supported API experience and should stay verified.

- Keep one representative example for the minimal scaffolding workflow.
- Keep one complex example for custom templates and multi-project generation.
- Add or update smoke tests whenever an example changes.
- Prefer lightweight smoke coverage over infrastructure-heavy end-to-end tests.

## Issue Scope

When opening or editing an issue, follow the
[Issue Conventions in AGENTS.md](AGENTS.md#issue-conventions), including the
repository-scope checks. Describe this repository's problem and acceptance
criteria, and explain why any external repository reference is relevant.

## Title Convention

This section is the single source of truth for issue, pull request, and commit titles in this repository. `AGENTS.md`, the pull request template, the issue forms, and the documentation site point here instead of restating the rules.

Issues, pull requests, and the final squash commit on the default branch all use:

```text
type: description
type(scope): description
```

- Write titles in English.
- `type` and `scope` are lowercase. Put exactly one space after the colon.
- `scope` is optional. Add it only when it narrows the area; do not add one just for uniformity.
- `description` states what changes and why, concisely. Start with a lowercase word, but keep the spelling of API names, acronyms, error codes, and proper nouns.
- No trailing period.
- No priority, size, status, or owner markers, and no bracket prefixes such as `[Bug]`, `[Feature]`, or `[WIP]`. Use labels and Draft pull requests instead.
- An issue title may describe the problem; the pull request title describes the change that resolves it. Keep them aligned when they cover the same work, without forcing identical wording when the scope differs.
- Do not put issue numbers in pull request titles. Link issues in the pull request body with `Closes #123` or `Refs #123`.

| type | use for |
|---|---|
| `feat` | a user-facing feature or capability |
| `fix` | a bug fix in product behavior |
| `docs` | documentation only |
| `test` | adding or changing tests |
| `perf` | a performance improvement |
| `refactor` | internal restructuring that keeps external behavior |
| `ci` | CI and automation workflows |
| `build` | build, packaging, and dependency changes |
| `chore` | maintenance that fits none of the above |
| `style` | formatting only, no behavior change |
| `revert` | reverting an earlier change |

A breaking change adds `!` before the colon: `type!: description` or `type(scope)!: description`. Whether a change is breaking, and how it is released, is decided by the Release Process in [AGENTS.md](AGENTS.md), not by the title alone. Release Please reads these titles from the squash commits on `main`: `fix` and `feat` drive the version bump, and the other types only shape the changelog.

Examples:

```text
fix: reject an existing output directory
feat(cli): add a JSON output option
docs(readme): clarify the local setup steps
refactor!: rename the public configuration keys
```

Not accepted: `[Bug] crash on save` (bracket prefix, no type), `Fix: crash on save` (uppercase type), `feature: add export` (type not in the table), `fix: crash on save.` (trailing period), `fix: reject an existing output directory (#503)` (the pull request number belongs in the body).

Pull requests are squash-merged and the pull request title becomes the final commit title. GitHub appends the pull request number by itself, so `fix: reject an existing output directory` lands on `main` as `fix: reject an existing output directory (#503)`. Do not write that number into the title yourself — the check rejects a title ending in `(#123)`, because it would be doubled. Link the issue from the pull request body instead, for example `Closes #503`. The **PR title** check validates the format whenever a pull request is opened, edited, reopened, or updated. Individual commits on a branch are not checked.

Issue titles are not enforced. Anyone can open an issue without knowing this convention; maintainers adjust the title during triage.

### Breaking-change classification

Use `!` in a Conventional Commit/PR title, or a `BREAKING CHANGE:` footer in the **final squash commit**, only when a change makes an existing supported consumer usage incompatible or changes a supported observable contract incompatibly. Base the decision on verified behavior before and after the change, not on size, risk, security motivation, or which tool authored it. Public APIs, required configuration, authentication defaults, supported runtimes, published output formats, and generated application behavior may all be contracts. A security fix can be breaking if it changes a supported calling pattern; a refactor, dependency bump, CI scan, test change, or performance fix is not automatically breaking. When unsure, verify the affected contract before applying the marker. The existing PR-title check validates **syntax**, not compatibility. A squash commit marker influences Release Please; a Markdown `## BREAKING CHANGE` heading in a PR body alone does **not** guarantee that the final commit is marked breaking.

### Local classification examples

- **Breaking:** #451 changed newly generated LangGraph execution routes from anonymous
  access to requiring a Function key in Azure unless `LANGGRAPH_PUBLIC_DEMO=true`.
  Consumers generating or regenerating those files face a different authentication
  contract; unchanged existing deployments are not migrated.
- **Not automatically breaking:** scanning the same generated files in CI without
  changing generator inputs, output, or runtime behavior, or an internal routing
  refactor that preserves supported commands, errors, and generated files.
- **Verify first:** a proposed removal of a deprecated CLI alias or change to the
  default scaffold must be checked against supported invocations and regeneration
  consumers before choosing the marker and documenting migration.

## Releases

Merging to `main` does not publish a release.

Release Please keeps an open **Release PR** showing what the next version would
be; merging that PR is what cuts the release, and it is what creates the `v*`
tag that starts the publish workflow. Publishing happens only after the release
verification requirements have been satisfied. Contributors never need to bump a
version or tag anything in an ordinary pull request.


For this primarily solo-maintained package, routine user-facing changes
are normally bundled into **at most one planned release per week**, with
no obligation to release during a quiet week. Urgent security, production
regression and failed-candidate corrections can be shipped sooner after
the maintainer records the reason in the Release PR.

See [release cadence and emergency exceptions](docs/release_process.md#release-cadence)
and `AGENTS.md` for the maintainer-only procedure.

## Code of Conduct

Be respectful and inclusive. See our [Code of Conduct](CODE_OF_CONDUCT.md) for details.
