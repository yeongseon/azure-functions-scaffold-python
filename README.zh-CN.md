# Azure Functions Scaffold

[![PyPI](https://img.shields.io/pypi/v/azure-functions-scaffold.svg)](https://pypi.org/project/azure-functions-scaffold/)
[![Downloads](https://static.pepy.tech/badge/azure-functions-scaffold/month)](https://pepy.tech/project/azure-functions-scaffold)
[![Python Version](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue)](https://pypi.org/project/azure-functions-scaffold/)
[![CI](https://github.com/yeongseon/azure-functions-scaffold-python/actions/workflows/ci-test.yml/badge.svg)](https://github.com/yeongseon/azure-functions-scaffold-python/actions/workflows/ci-test.yml)
[![Publish to PyPI](https://github.com/yeongseon/azure-functions-scaffold-python/actions/workflows/publish-pypi.yml/badge.svg)](https://github.com/yeongseon/azure-functions-scaffold-python/actions/workflows/publish-pypi.yml)
[![Security Scans](https://github.com/yeongseon/azure-functions-scaffold-python/actions/workflows/security.yml/badge.svg)](https://github.com/yeongseon/azure-functions-scaffold-python/actions/workflows/security.yml)
[![codecov](https://codecov.io/gh/yeongseon/azure-functions-scaffold-python/branch/main/graph/badge.svg)](https://codecov.io/gh/yeongseon/azure-functions-scaffold-python)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit)](https://pre-commit.com/)
[![Docs](https://img.shields.io/badge/docs-yeongseon.dev-blue)](https://yeongseon.dev/azure-functions-python/scaffold/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

其他语言: [English](README.md) | [한국어](README.ko.md) | [日本語](README.ja.md)

> ℹ️ 本翻译由社区维护，仅供参考，可能落后于最新的 [English README](README.md)。请以英文版为准。

用于生产级 Azure Functions Python v2 项目的脚手架 CLI.

Python 版本支持: Azure Functions 上 3.11-3.14 均为 GA。详情请参阅 [Python 版本支持](docs/guide/configuration.md#python-version-support)。

## 为什么使用 `afs new` 而不是 `func init`？

`afs new` **不是** [Azure Functions Core Tools](https://learn.microsoft.com/azure/azure-functions/functions-run-local) 的替代品，而是它们的补充。请根据您的具体情况选择。

| 关注点 | `func init` + `func new` (官方) | `afs new` (本项目) |
|---|---|---|
| 维护者 | Microsoft | 社区 |
| 范围 | 最小化 Functions 骨架 | 生产导向的、带最佳实践的启动模板 |
| 项目布局 | 仅 `function_app.py` + `host.json` | 分层结构：`app/functions/`, `app/services/`, `app/schemas/`, 测试, CI |
| 默认身份验证 | `AuthLevel.ANONYMOUS` | `AuthLevel.ANONYMOUS` (预置 Webhook HMAC 签名验证) |
| 日志 | `logging` 标准库 | `azure-functions-logging` 结构化 JSON 日志，预置 |
| 可观测性 | 无 | 可选 `azure-functions-doctor` 健康检查 |
| OpenAPI | 无 | 可选 `azure-functions-openapi` Swagger UI |
| 校验 | 无 | 可选 `azure-functions-validation` (Pydantic) |
| 测试脚手架 | 无 | `pytest` 设置 + 示例测试 |
| CI | 无 | 生成 GitHub Actions 工作流 |
| 模板 | 按触发器的空白函数 | 触发器 + 业务模式模板 (HTTP CRUD, Webhook, 队列工人等) |
| 可扩展性 | 一次性 | `afs api add`, `afs advanced add` 等可扩展现有项目 |
| 锁定 (Lock-in) | 无 | 生成代码方式；脚手架生成后对 `afs` 无运行时依赖 |

**选择 `func init` 的场景：** 当您需要最小的起始点、正在遵循 Microsoft 官方教程，或需要匹配 Azure Functions 文档中的确切布局时。

**选择 `afs new` 的场景：** 当您想要一个从第一次提交就具备结构化日志、合理的身份验证默认值、分层结构和 CI 的项目，并且之后可以通过 `afs api add` 等命令进行扩展时。

您也可以从 `func init` 开始并手动迁移；`afs new` 不会锁定您。生成的项目是纯粹的 Azure Functions Python 代码 —— 对此 CLI 没有运行时依赖。

## 为什么使用它

启动新的 Azure Functions 项目意味着设置样板文件：`host.json`、`function_app.py`、目录结构、工具配置和测试。`azure-functions-scaffold` 通过一个命令生成生产级项目布局，让你从一开始就专注于业务逻辑。

```mermaid
flowchart LR
    Dev(["开发者"])
    CLI["afs new my-api"]
    T["模板"]
    P["生成的项目"]
    VAL["azure-functions-validation"]

    Dev --> CLI
    CLI --> T
    T --> P
    CLI --> VAL
    VAL --> P
```

## 范围

- Azure Functions Python **v2 编程模型**
- 基于装饰器的 `func.FunctionApp()` 应用
- CLI 驱动的项目生成与扩展
- HTTP、Timer、Queue、Blob、Service Bus、Event Hub、Cosmos DB、Durable Functions、AI (Azure OpenAI) 和 LangGraph 触发器模板

此工具用于生成项目脚手架，**不**提供运行时库。

## 功能

- 意图驱动的生成命令: `afs api new`、`afs worker <trigger>`、`afs ai agent`
- 项目扩展命令: `afs api add`、`afs advanced add`
- 可选集成: `--with-openapi`、`--with-validation`、`--with-doctor`
- 预设工具级别: `--preset minimal|standard|strict`
- 面向高级用户的细粒度参数控制: `afs advanced new`
- 短别名: `afs` 可替代 `azure-functions-scaffold`

## 安装

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install azure-functions-scaffold
```

## 快速开始

使用以下 4 个步骤创建并运行本地 HTTP 函数:

1. 安装 CLI。
2. 生成一个新项目。
3. 安装项目依赖。
4. 启动本地 Functions 运行时。

```bash
afs api new my-api --python-version 3.11
cd my-api
python -m pip install -e .
```

已使用 PyPI 0.9.1、Python 3.11 和 Core Tools 4.8.0 验证；不包含 `main`
中的未发布更改。将以下内容保存到 `local.settings.json`，仅用于 HTTP
健康检查。不要提交此文件或任何密钥。

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "",
    "FUNCTIONS_WORKER_RUNTIME": "python"
  }
}
```

需要 Core Tools v4；未安装时无法验证 HTTP 运行。不要将此设置用于依赖存储的
工作进程。详情请参阅[英文入门指南](docs/guide/getting-started.md)。

```bash
func start
```

在浏览器中打开 `http://localhost:7071/api/health`。

预期响应:

```json
{"status": "ok"}
```

项目名称必须以字母或数字开头，并且只能使用字母、数字、
连字符或下划线。

## 生成结果

生成的布局将触发器绑定、业务逻辑、共享运行时关注点和测试分离，
使团队可以在不把所有内容都耦合到 `function_app.py` 的情况下
扩展端点。

```text
my-api/
|- function_app.py          # Azure Functions v2 entrypoint
|- host.json                # Runtime configuration
|- local.settings.json.example
|- pyproject.toml           # Dependencies and tooling config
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
|  |  `- webhooks.py        # Webhook request/response models
|  `- services/
|     |- health_service.py   # Health check logic
|     `- webhook_service.py  # Webhook processing logic
`- tests/
   |- test_health.py        # Health endpoint tests
   `- test_webhooks.py      # Webhook endpoint tests
```

此布局的优势:

- 将触发器特定代码放在 `app/functions` 中。
- 将可复用的业务规则放在 `app/services` 中。
- 将模型契约放在 `app/schemas` 中。
- 将可观测性与运行时辅助放在 `app/core` 中。
- 将集成检查放在 `tests` 中。

## 模板

| 模板 | 命令 | 使用场景 |
| --- | --- | --- |
| http | `afs api new my-api` | REST API、Webhook |
| timer | `afs worker timer my-job` | 定时任务、Cron |
| queue | `afs worker queue my-worker` | 消息处理 (Azurite) |
| blob | `afs worker blob my-blob` | 文件处理 (Azurite) |
| servicebus | `afs worker servicebus my-bus` | 企业消息传递 |
| eventhub | `afs worker eventhub my-hub` | 高吞吐量事件流摄取 |
| cosmosdb | `afs advanced new --template cosmosdb my-processor` | Cosmos DB 变更源处理 |
| durable | `afs advanced new --template durable my-workflow` | 编排工作流 |
| ai | `afs advanced new --template ai my-ai-api` | Azure OpenAI 聊天完成端点 |

注意: `afs` 是 `azure-functions-scaffold` 的简称。两者都可用。

模板默认值:

- `http`: 健康检查端点和 Webhook 接收器（支持 HMAC 签名验证）。
- `timer`: 使用 NCRONTAB 表达式设置的定时触发器。
- `queue`: 为本地 Azurite 开发准备好的 Storage Queue 触发器。
- `blob`: 用于文件摄取流水线的 Blob 触发器脚手架。
- `servicebus`: 带开发占位符的 Service Bus 触发器脚手架。
- `eventhub`: 使用 `EventHubConnection` 的 Event Hub 触发器脚手架，适用于高吞吐量事件流。
- `cosmosdb`: 使用 `CosmosDBConnection` 和租约容器的 Cosmos DB 变更源处理器。
- `durable`: 包含 HTTP 启动器、编排器和活动示例的 Durable Functions 脚手架 (需要 Azurite)。
- `ai`: 需要 `AZURE_OPENAI_ENDPOINT`、`AZURE_OPENAI_API_KEY` 和 `AZURE_OPENAI_DEPLOYMENT` 设置的 Azure OpenAI 聊天端点。

## 可选功能

- `--with-openapi` - Swagger UI + OpenAPI 规范端点
- `--with-validation` - Pydantic 请求/响应校验
- `--with-doctor` - 健康检查诊断
- `--azd` - 生成 `azure.yaml` 服务配置。`infra/` 中的预配文件由用户提供。
- `--with-db` - 数据库绑定 (SQLAlchemy) *(计划中 — CLI中尚未可用)*
- `--preset minimal|standard|strict` - 工具配置等级

意图驱动命令会预先选择常见功能组合。如果需要直接控制参数，请使用 `afs advanced new <name>`。

组合示例:

```bash
afs api new --help
afs advanced new --help
```

`--preset` 和功能选择选项仅适用于 `afs advanced new`。

## 扩展项目

向现有脚手架项目添加函数:

```bash
afs api add get-user --project-root ./my-api
afs advanced add timer cleanup --project-root ./my-api
afs advanced add queue sync-jobs --project-root ./my-api
afs advanced add blob ingest-reports --project-root ./my-api
afs advanced add servicebus process-events --project-root ./my-api
```

在写入文件前预览新增内容:

```bash
afs advanced add servicebus process-events --project-root ./my-api --dry-run
```

常见扩展流程:

1. 使用 `afs api add <name>` 或 `afs advanced add <trigger> <name>` 添加触发器。
2. 在 `app/services` 下实现业务逻辑。
3. 必要时更新 `app/schemas` 中的契约。
4. 在 `tests` 中新增或更新测试。

## 部署

```bash
func azure functionapp publish <APP_NAME>
```

发布前:

- 设置生产连接所需的应用配置。
- 检查 `host.json` 与函数授权级别。
- 运行项目检查（`pytest`、lint 和格式化）。
- 使用 `func start` 在本地验证启动。

## 文档

- 完整文档: [yeongseon.dev/azure-functions-python/scaffold](https://yeongseon.dev/azure-functions-python/scaffold/)
- Python 版本支持: [`docs/guide/configuration.md#python-version-support`](docs/guide/configuration.md#python-version-support)
- 快速开始: [`docs/guide/getting-started.md`](docs/guide/getting-started.md)
- CLI 参考: [`docs/reference/cli.md`](docs/reference/cli.md)
- 项目结构: [`docs/guide/project-structure.md`](docs/guide/project-structure.md)
- 模板: [`docs/guide/templates.md`](docs/guide/templates.md)
- 故障排查: [`docs/guide/troubleshooting.md`](docs/guide/troubleshooting.md)

## 开发

使用 Makefile 命令作为标准入口:

```bash
make install
make check-all
make docs
make build
```

## 生态系统

本包是 **Azure Functions Python DX Toolkit** 的一部分。

**设计原则：** `azure-functions-scaffold` 负责项目生成与模板展开。它不提供运行时库 —— 运行时行为归属于 [`azure-functions-openapi`](https://github.com/yeongseon/azure-functions-openapi-python)（API 文档与规范生成）、[`azure-functions-validation`](https://github.com/yeongseon/azure-functions-validation-python)（请求/响应校验）和 [`azure-functions-langgraph`](https://github.com/yeongseon/azure-functions-langgraph-python)（LangGraph 运行时暴露）。

| 包 | 职责 |
|---------|------|
| [azure-functions-openapi-python](https://github.com/yeongseon/azure-functions-openapi-python) | OpenAPI 规范生成与 Swagger UI |
| [azure-functions-validation-python](https://github.com/yeongseon/azure-functions-validation-python) | 请求/响应校验与序列化 |
| [azure-functions-db-python](https://github.com/yeongseon/azure-functions-db-python) | 基于 SQLAlchemy 的数据库集成助手（基于轮询的伪触发器，输入/输出/客户端注入） |
| [azure-functions-langgraph-python](https://github.com/yeongseon/azure-functions-langgraph-python) | 面向 Azure Functions 的 LangGraph 部署适配器 |
| **azure-functions-scaffold-python** | 项目脚手架 CLI |
| [azure-functions-logging-python](https://github.com/yeongseon/azure-functions-logging-python) | 结构化日志与可观测性 |
| [azure-functions-doctor-python](https://github.com/yeongseon/azure-functions-doctor-python) | 部署前诊断 CLI |
| [azure-functions-cookbook-python](https://github.com/yeongseon/azure-functions-cookbook-python) | 内部实践示例 — 可运行的完整工具链演示 |

## 免责声明

本项目是独立的社区项目，与 Microsoft 没有关联，
也未获得 Microsoft 认可或维护。

Azure 和 Azure Functions 是 Microsoft Corporation 的商标。

## 许可证

MIT
