# Templates

The CLI supports the most common Azure Functions triggers. Each trigger-based template follows the Blueprint pattern, automatically generating the trigger, a corresponding service, and a test file. The LangGraph template uses a different structure based on `LangGraphApp`. To preview the exact files each template produces, see [Generated Output](generated-output.md).

### Template Overview

| Template | CLI Command | Primary Use Case |
| :--- | :--- | :--- |
| **HTTP** | `afs new <name>` | APIs, webhooks, synchronous requests. |
| **Timer** | `afs worker timer <name>` | Scheduled tasks, clean-up jobs, reports. |
| **Queue** | `afs worker queue <name>` | Async message processing from Azure Storage. |
| **Blob** | `afs worker blob <name>` | File processing, image resizing, data ingestion. |
| **Service Bus** | `afs worker servicebus <name>` | Enterprise messaging with topics or queues. |
| **Event Hub** | `afs worker eventhub <name>` | High-throughput event stream ingestion. |
| **CosmosDB** | `afs advanced new --template cosmosdb --preset standard <name>` | Change feed processing from Cosmos DB containers. |
| **Durable** | `afs advanced new --template durable --preset standard <name>` | Orchestrated workflows with activities and fan-out. |
| **AI** | `afs advanced new --template ai --preset standard <name>` | Azure OpenAI chat completion endpoints. |
| **LangGraph** | `afs ai agent <name>` | LangGraph agent deployment on Azure Functions. |

### HTTP Template

The default template for building RESTful APIs.

### Template and preset comparison

The following inventory was checked using **published 0.9.1**, target Python
3.11, with all three presets for each listed template. Common runtime
dependencies for these nine Blueprint templates are `azure-functions`,
`azure-functions-logging` and `orjson`. A preset does not provision resources.

| Template / use case | Generated components | Extra runtime dependencies | Azure resources when deployed | Local requirements | HTTP auth in published 0.9.1 |
|---|---|---|---|---|---|
| HTTP API / webhook | Health, webhook, schemas, services | API intent: OpenAPI, validation, Pydantic, Doctor; advanced baseline: none | Function App + host storage | Core Tools; health needs no service credentials | Health/docs anonymous; webhook FUNCTION + HMAC |
| Timer / scheduled work | Timer Blueprint + maintenance service | None | Function App + host storage | Core Tools + local storage/emulator for schedule monitoring | No HTTP route |
| Queue / async messages | Queue Blueprint + service | None | Storage queue + Function App | Core Tools + storage service/emulator | No HTTP route |
| Blob / file ingestion | Blob Blueprint + service | None | Storage container + Function App | Core Tools + storage service/emulator | No HTTP route |
| Service Bus / messaging | Service Bus Blueprint + service | None | Service Bus queue + Function App/storage | Core Tools + reachable broker | No HTTP route |
| Event Hub / streams | Event Hub Blueprint + service | None | Event Hub + Function App/storage | Core Tools + reachable event service | No HTTP route |
| CosmosDB / change feed | CosmosDB Blueprint + service | None | Cosmos DB container/leases + Function App/storage | Core Tools + compatible Cosmos DB service/emulator | No HTTP route |
| Durable / orchestration | Starter, orchestrator, activity + service | `azure-functions-durable` | Function App + durable storage | Core Tools + Azurite/storage | Starter FUNCTION |
| AI / chat completion | HTTP chat Blueprint + service | `openai` | Function App/storage + Azure OpenAI deployment | Core Tools; completion requires endpoint, deployment and credentials | Chat FUNCTION |

Only generation was checked for service-backed templates here; no broker,
database, Azure deployment or billable completion was exercised. Toolkit wiring
is template-specific: logging is present in these Blueprint templates; OpenAPI
and validation are HTTP-only. Doctor is selected by the API intent or explicitly
with `--with-doctor` where supported. No database toolkit integration is generated
by a `--with-db` option: that option is not in the supported CLI.

| Preset | Use case | Components / dev dependencies | Resources, auth and local services |
|---|---|---|---|
| minimal | Bring your own tooling | Application layers retained; no tests or dev extras | Unchanged by preset |
| standard | Normal worker development; advanced command default | Generated tests, pytest + Ruff | Unchanged by preset |
| strict | Typed API development; API intent default | Standard + mypy | Unchanged by preset; not a security certification |

See [Project Structure](project-structure.md#template-and-preset-differences)
for per-preset file counts. `--github-actions` is separate from the preset;
`--azd` generates service configuration, not provisioned resources or credentials.

!!! warning "Published output versus unreleased/main"
    The authorization entries above describe 0.9.1, not a promise that every
    current template is secure. Main contains unreleased security changes, so
    review the actual generated bindings. The worked auth-customization tutorial
    remains contributor-reserved in
    [#522](https://github.com/yeongseon/azure-functions-scaffold-python/issues/522).
    See [generated-app security](security.md) for deployment boundaries.

### Generate the HTTP starter

```bash
afs new my-api
```

*   **Generates**: `app/functions/health.py`, `app/functions/webhooks.py`, `app/services/health_service.py`, `app/services/webhook_service.py`, `tests/test_health.py`, `tests/test_webhooks.py`.
*   **Key points**: Includes a `GET /api/health` endpoint (anonymous auth) and a `POST /api/webhooks/inbound` endpoint (FUNCTION auth, HMAC-SHA256 signature verification).

#### Choosing an HTTP starter

`afs new` (identical to `afs api new`) is the **opinionated production API scaffold**, not a minimal
one. It enables the `strict` preset plus OpenAPI, request validation and Doctor. When you want less
generated code, choose a different command rather than a different template:

| Command | Files | Runtime dependencies | Dev extras | Notes |
| :--- | ---: | :--- | :--- | :--- |
| `afs new <name>` / `afs api new <name>` | 25 | `azure-functions`, `azure-functions-logging`, `orjson`, `azure-functions-openapi`, `pydantic`, `azure-functions-doctor` | `pytest`, `ruff`, `mypy` | Production-oriented: OpenAPI docs, validation, Doctor, strict tooling. |
| `afs advanced new <name>` (preset `standard`) | 25 | `azure-functions`, `azure-functions-logging`, `orjson` | `pytest`, `ruff` | Same layered layout and tests, no OpenAPI/validation/Doctor. |
| `afs advanced new --preset minimal <name>` | 23 | `azure-functions`, `azure-functions-logging`, `orjson` | none | Smallest generated project from this tool: same layered layout, no generated `tests/`, no dev tooling. |
| `func init` + `func new` | n/a | `azure-functions` | n/a | Official Core Tools; smallest possible start, no layered structure. |

The `minimal` preset changes **tooling only**: it removes the generated tests and dev extras but keeps
the layered `app/` structure (`core`, `dependencies`, `functions`, `schemas`, `services`), the health
and webhook functions, structured logging and `orjson`. It is a lighter project, not a single-file one.
`tests/test_simple_http_starter_contract.py` pins these file lists and dependency sets, so this table
cannot drift unnoticed. None of the commands above changed.

### Timer Template

Triggers functions on a schedule using CRON expressions.

```bash
afs worker timer nightly-job
```

*   **Generates**: `app/functions/timer.py`, `app/services/maintenance_service.py`, `tests/test_timer.py`.
*   **Key points**: Default schedule is set to `0 */5 * * * *` (every 5 minutes) in `host.json` or the trigger decorator.

**Try it offline with a synthetic timer**

From a checkout of this repository, `pytest tests/test_worker_smoke_timer.py --no-cov` generates this
worker into a temporary directory and calls `cleanup` with a locally constructed
`azure.functions.TimerRequest` stand-in (on time and past due), so it needs no Azure, credentials,
network access, Functions host or wall-clock time. Invoking the handler this way does not certify CRON
scheduling, catch-up behavior or an Azure deployment; only a real host verifies when the trigger fires.
Inside a generated project, `make test` runs the project's own `tests/test_timer.py` the same way.

### Queue Template

Reacts to messages added to an Azure Storage Queue.

```bash
afs worker queue my-queue-processor
```

*   **Generates**: `app/functions/queue.py`, `app/services/queue_service.py`, `tests/test_queue.py`.
*   **Key points**: Requires `AzureWebJobsStorage` connection string.

**Try it offline with a synthetic message**

From a checkout of this repository, `pytest tests/test_worker_smoke_queue.py --no-cov` generates this
worker into a temporary directory, calls `process_queue_message` with a synthetic
`azure.functions.QueueMessage`, and checks the logged payload and the declared trigger. It does not
require Azure, Azurite, credentials, network access or a Functions host. Only a real host and Storage
Queue can verify polling, visibility timeouts, dequeue counts and poison-queue handling. Inside a
generated project, `make test` runs the project's own `tests/test_queue.py` the same way.

!!! tip "Local Development"
    Use [Azurite](https://github.com/Azure/Azurite) to simulate Azure Storage Queues locally.

### Blob Template

Triggers when a blob is uploaded or updated in a storage container.

```bash
afs worker blob my-image-resizer
```

*   **Generates**: `app/functions/blob.py`, `app/services/blob_service.py`, `tests/test_blob.py`.
*   **Key points**: Default container path is `samples-workitems/{name}`.

**Try it offline with a fake `InputStream`**

From a checkout of this repository, `pytest tests/test_worker_smoke_blob.py --no-cov` generates this
worker into a temporary directory, calls `process_blob` with an in-memory `azure.functions.InputStream`
test double, and checks the logged description and the declared trigger. It does not require Azure,
Azurite, credentials, network access or a Functions host. What it does not prove: blob event delivery,
polling latency, blob receipts and poison-blob handling, or the behavior of the real stream object the
host supplies; those need separate integration certification against a real host and Storage account.
Inside a generated project, `make test` runs the project's own `tests/test_blob.py` the same way.

### Service Bus Template

Handles high-throughput enterprise messages from Service Bus queues or topics.

```bash
afs worker servicebus my-bus-listener
```

*   **Generates**: `app/functions/servicebus.py`, `app/services/servicebus_service.py`, `tests/test_servicebus.py`.
*   **Key points**: Uses a `ServiceBusConnection` placeholder in your settings.

**Try it offline with a synthetic message**

From a checkout of this repository, `pytest tests/test_worker_smoke_servicebus.py --no-cov` generates
this worker into a temporary directory, calls `process_servicebus_message` with a synthetic
`azure.functions.ServiceBusMessage`, and checks the logged payload, the handler signature and the
declared trigger. It does not require a broker, credentials, network access or a Functions host.
Message locks, completion and abandon, dead-lettering, sessions and delivery counts can only be verified
with a real host and Service Bus. Inside a generated project, `make test` runs the project's own
`tests/test_servicebus.py` the same way.

### Event Hub Template

Ingests high-throughput event streams from Azure Event Hubs.

```bash
afs worker eventhub my-event-processor
```

*   **Generates**: `app/functions/eventhub.py`, `app/services/eventhub_service.py`, `tests/test_eventhub.py`.
*   **Key points**: Uses an `EventHubConnection` placeholder. Default event hub name is `my-event-hub`.

**Try it offline with a synthetic message**

From a checkout of this repository, `pytest tests/test_worker_smoke_eventhub.py --no-cov` generates
this worker into a temporary directory, calls `process_event` with a synthetic
`azure.functions.EventHubEvent`, and checks the logged payload and the declared trigger. It does not
require Azure, credentials, network access or a Functions host. A real host and Event Hubs are still
needed to verify listener startup, partition ownership, checkpointing and batching. Inside a generated
project, `make test` runs the project's own `tests/test_eventhub.py` the same way.

### CosmosDB Template

Reacts to document changes via the Cosmos DB change feed.

```bash
afs advanced new --template cosmosdb --preset standard my-processor
```

*   **Generates**: `app/functions/cosmosdb.py`, `app/services/cosmosdb_service.py`, `tests/test_cosmosdb.py`.
*   **Key points**: Uses `cosmos_db_trigger_v3` binding. Requires `CosmosDBConnection` and a lease container for tracking.

**Try it offline with synthetic change-feed documents**

From a checkout of this repository, `pytest tests/test_worker_smoke_cosmosdb.py --no-cov` generates this
template into a temporary directory, calls `process_cosmos_changes` with a synthetic
`azure.functions.DocumentList`, and checks the logged change count and the declared trigger. It does not
require Azure, the emulator, credentials, network access or a Functions host. It does not validate
leases, checkpointing, permissions or production change feed behavior; those need a real host and Cosmos
DB. Inside a generated project, `make test` runs the project's own `tests/test_cosmosdb.py` the same way.

!!! tip "Local Development"
    Use the [CosmosDB Emulator](https://learn.microsoft.com/en-us/azure/cosmos-db/emulator) for local change feed testing.

### Durable Template

Builds orchestrated workflows with an HTTP starter, orchestrator, and activity functions.

```bash
afs advanced new --template durable --preset standard my-workflow
```

*   **Generates**: `app/functions/durable.py`, `app/services/durable_service.py`, `tests/test_durable.py`.
*   **Key points**: Uses `azure.durable_functions`. Requires Azurite for state management.

### AI Template

Creates an HTTP endpoint backed by Azure OpenAI for chat completions.

```bash
afs advanced new --template ai --preset standard my-ai-api
```

*   **Generates**: `app/functions/ai.py`, `app/services/ai_service.py`, `tests/test_ai.py`.
*   **Key points**: Requires `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, and `AZURE_OPENAI_DEPLOYMENT` settings.

### LangGraph Template

Deploys a LangGraph agent as an Azure Functions app using `azure-functions-langgraph`.

```bash
afs ai agent my-agent
```

*   **Generates**: `app/graphs/echo_agent.py`, `function_app.py`, `tests/test_echo_agent.py` and `tests/test_auth_profile.py` (standard and strict presets).
*   **Key points**: Uses `LangGraphApp` to register graphs. Default scaffold includes an echo agent.

### What's Next?

Enhance your project with [Features and Presets](features.md) like OpenAPI or Pydantic validation.

Want to see exactly what each template produces? Check the [Generated Output](generated-output.md) reference for per-template project trees and `function_app.py` / `host.json` snippets.
