# Generated application security

## Published version boundary

The first-run guide is verified against **PyPI 0.10.0**. On that version the
HTTP health and optional documentation routes are anonymous; webhook execution
declares FUNCTION and checks HMAC. The standalone AI chat and Durable starter
routes in that published output also declare FUNCTION. Main includes unreleased
changes: do not infer deployed authorization from the repository's current
templates or a release candidate. Inspect the files your installed CLI generated.
The existing hardening notes below describe current main unless stated otherwise.

Presets select tooling, not authorization policy. Function keys are shared
application secrets, not user authentication, tenant isolation or per-user
permissions. Send keys via `x-functions-key` rather than a query string that may
be logged. Local Core Tools does not enforce them by default; local health
success is not evidence that deployed access control is correct. Keep local
hosts private and do not expose them through a public tunnel casually.

## Local settings, secrets and identity

- Commit example placeholders only. Keep real `local.settings.json` ignored,
  and check staged files before committing. Never place keys in generated source,
  screenshots, logs or issue reports. Rotate a secret if it has been exposed.
- Core Tools supplies `Values` from local settings as environment variables.
  Production app settings must be configured separately; a local file does not
  configure Azure. An arbitrary `.env` file is not automatically loaded by these
  templates.
- For an HTTP-only health check, use the minimal settings in
  [Getting Started](getting-started.md#run-locally). Storage-backed templates have
  other requirements; the HTTP-only empty-storage setting is not universal.
- The webhook needs its own strong signing secret before real use. A function key
  does not replace signature validation, replay controls or application identity.
- Managed identity is **not configured by generation**. Using identity-based
  access requires service/SDK/binding support, a configured identity, appropriate
  role assignments and deployment-specific settings. Do not simply replace an
  API key with an identity name and assume access will work.
- Use a suitable secret store and least-privilege app settings for services that
  still require credentials. Generated `azure.yaml` does not provision these.

These are boundaries and a review checklist, not a claim of “secure by default.”
The detailed auth-customization walkthrough remains tracked separately in
[#522](https://github.com/yeongseon/azure-functions-scaffold-python/issues/522).

New LangGraph apps declare `func.AuthLevel.FUNCTION` on invoke/stream routes.
In Azure, send the function key in `x-functions-key`, not URLs. Core Tools local
`func start` does not enforce function keys: local requests can succeed without
keys even when bindings declare FUNCTION. Local success is not an authentication test.

Only for a deliberately public demo, set `LANGGRAPH_PUBLIC_DEMO=true` in the
generated project's environment/app settings before startup. Only the exact lowercase
string `true` selects ANONYMOUS; `True`, `TRUE`, `1`, `yes`, empty, ` true ` and
newline variants keep FUNCTION. The template emits a Python `UserWarning` during
indexing, proven visible in local Core Tools host output (not a guarantee for every
cloud logging configuration). The demo profile selects ANONYMOUS, so graph routes
are public; the `UserWarning` is the signal. Never enable the demo profile in production. Existing projects are not rewritten.
This new-project deployment compatibility change needs maintainer release review;
it does not change the scaffolder CLI or Python API.

A function key is application-level access control, not user identity or per-user
authorization. Configure identity and consult the
[LangGraph library documentation](https://github.com/yeongseon/azure-functions-langgraph-python)
for `ThreadAuthorizer` guidance. Do not assume a key isolates thread owners.

HTTP health stays anonymous and returns only `{"status": "ok"}`. Optional OpenAPI
and Swagger routes intentionally demonstrate public docs locally; remove or restrict
those routes before production. They describe the API, not its deployment secrets.

Webhooks use FUNCTION plus HMAC-SHA256 in Azure. Missing, malformed, wrong or tampered
signatures fail; comparisons use `hmac.compare_digest`. A 1 MiB application bound
rejects large bodies before HMAC/JSON parsing. Configure host/proxy ingress limits
too, since the handler sees an already-buffered body. Logs and validation errors do
not include payload fields. The example in-memory store is not replay protection.
Use provider-signed timestamps, a freshness window and durable delivery-ID
deduplication; verify that the timestamp is covered by the signature. Define retry,
idempotency and key-rotation procedures with your sender.

AI application logs contain sizes rather than prompt or completion content. Review
provider SDK tracing before enabling DEBUG in production. The partial is an echo
demo and has no backend retries; the standalone service delegates to the SDK.
Apply identity, gateway rate limits/concurrency caps, token limits, per-user quotas,
provider budgets and cost alerts before exposing billable AI/agent routes.

Symlinked ancestors and a valid selected destination alias are supported: the
destination resolves to a canonical root. Dangling destination links, a symlinked
project directory, and links along generated output paths that escape the canonical
project root are rejected. Outside data is never followed during staged replacement
or cleanup. Avoid concurrent untrusted mutation of the selected directory.

Path arguments are canonicalised before use, so when a destination or project root is given
through an alias or a relative spelling, status messages print the canonical path rather than
the spelling you typed; the generated files are identical.

Expansion commands enforce the same canonical-root preflight before any file or
registration update. Function/route/resource modules, tests, schemas, services and
configuration targets cannot escape through symlinks. In-root links and project-root
aliases remain supported. Dangling/looping paths produce a normal CLI error without
changing either tree. This is pathname-based protection, not directory-handle anchored;
concurrent untrusted path swaps remain a residual TOCTOU risk.

## Upgrading or regenerating

**BREAKING CHANGE for newly generated projects:** graph execution routes now require
a function key in Azure (`x-functions-key`). For an intentionally public demo only,
set exactly `LANGGRAPH_PUBLIC_DEMO=true`. Upgrading the scaffolder does not rewrite
existing generated projects; regenerating creates the new deployment contract.
Replacing a project requires explicit overwrite consent; publishing stages a new
tree and restores the original on publish failure. Do not concurrently mutate the
destination while generation runs; this is not an adversarial multi-user sandbox.

The rendered-output CI check scans all ten templates and three presets plus the AI
partial. No Bicep is currently generated, so Azure provisioning, HTTPS enforcement
and resource TLS configuration require deployment-specific validation. See the root
[security policy](https://github.com/yeongseon/azure-functions-scaffold-python/blob/main/SECURITY.md)
for scan evidence and blocking release dependency policy.
