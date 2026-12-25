# Azure Functions Scaffold

其他语言: [English](README.md) | [한국어](README.ko.md) | [日本語](README.ja.md)

> ℹ️ 本翻译由社区维护，仅供参考，可能落后于最新的 [English README](README.md)。请以英文版为准。

生成分层的 Azure Functions Python v2 启动项目，之后由你拥有并修改这些代码。
如果需要预先配置好的日志、API 集成和测试，而不是一个空白函数，请选择 scaffold。
该 CLI 只负责生成代码，不会托管你的应用，也不会让它具备生产环境级别的安全性。
如需最小的官方骨架，请使用 Microsoft 的 Core Tools。

## 安装

使用 Python 3.11–3.14，以下示例以 3.11 为准：

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install azure-functions-scaffold
```

Windows PowerShell 使用 `.venv\Scripts\Activate.ps1` 激活。
已针对公开发布的最新 **PyPI 0.10.0** 验证，而不是源码检出。
仓库 `main` 包含未发布的更改，请检查你实际安装版本的输出。
Python 3.10 会解析到较旧的包，请使用受支持的解释器。

## 快速开始

生成一个 HTTP API 并运行其测试，无需 Azure 账户：

```bash
afs api new my-api --python-version 3.11
cd my-api
python -m pip install -e '.[dev]'
python -m pytest -q
```

生成摘要：`http`、`strict`、Python `3.11`、`openapi, validation, doctor`。
未修改的已发布启动项目测试结果为 **15 passed**。
生成命令不会安装依赖项或启动宿主。
项目名必须以字母或数字开头，且只能包含字母、数字、连字符或下划线。
使用 `afs api new --help` 查看选项；预设和功能标志属于 `afs advanced new --help`，而不是 `afs api new`。
参见[命令和选项参考](docs/reference/cli.md#command-overview)。

如需发送真实的 HTTP 请求，请安装 [Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)，
然后在 `my-api/` 中创建被忽略的 `local.settings.json`：

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "",
    "FUNCTIONS_WORKER_RUNTIME": "python"
  }
}
```

此空存储配置**仅用于 HTTP 健康检查**。
生成的示例则选择 Azurite；若保留 `UseDevelopmentStorage=true`，请先启动 Azurite。
不要把仅用于 HTTP 的设置用于工作进程。
健康检查不需要 Webhook 密钥或 Azure 凭据。

在已激活的环境中，从 `my-api/` 启动宿主：

```bash
func start
```

在另一个终端中：

```bash
curl "http://localhost:7071/api/health"
```

预期结果：HTTP **200**，`Content-Type: application/json`：

```json
{"status": "ok"}
```

为避免端口冲突，已用 Python 3.11.15 和 Core Tools 4.8.0 在端口 7097 重新验证。
没有 Core Tools 时，测试和导入可以通过，但 HTTP 执行仍未验证。
本地请求默认不强制要求函数密钥。
完整流程、API URL 和验证范围见[入门指南](docs/guide/getting-started.md)。

## 为什么使用 `afs new` 而不是 `func init`？

- 需要最小的 Microsoft 官方骨架，或要完全遵循官方 Azure Functions 教程时，选择 **`func init`**。
- 需要分层代码、结构化日志、示例测试以及预先选好的 OpenAPI、validation 和 Doctor 集成时，选择 **scaffold**。
  GitHub Actions 通过 `--github-actions` 选择启用。

`afs new` 是 `afs api new` 的快捷方式，不能替代 Core Tools。
若要减少依赖项和工具，请对比 [HTTP 启动项目和预设](docs/guide/templates.md#choosing-an-http-starter)。
生成的项目对本 CLI 没有运行时依赖。

## 为什么使用它

减少设置 `host.json`、`function_app.py`、应用目录和工具所花的时间。
部署前请审查并调整生成的代码。

## 范围

Azure Functions Python **v2 编程模型**的项目生成和扩展。参见 [Python 版本支持](docs/guide/configuration.md#python-version-support)。

## 本包不做什么

不负责预配基础设施、配置身份、提供生产级授权，也不实现运行时集成。参见[安全指南](docs/guide/security.md)。

## 功能

集成和工具选项见 [Features & Presets](docs/guide/features.md)，命令列表见 [CLI 参考](docs/reference/cli.md)。
`afs` 是 `azure-functions-scaffold` 的简短别名。

## 生成结果

HTTP 启动项目分离 `app/functions/`, `app/services/`, `app/schemas/`, `app/core/`，
并包含 `function_app.py`、设置示例、依赖项和测试。参见[已验证的完整结构](docs/guide/project-structure.md#tree-view)。

## 模板

[Templates 指南](docs/guide/templates.md)是 `http`, `timer`, `queue`, `blob`, `servicebus`, `eventhub`, `cosmosdb`, `durable`,
`ai`, `langgraph` 的权威目录，包含命令和服务要求。
已发布的 HTTP 和 timer 测试/导入结果见[入门指南](docs/guide/getting-started.md#validate-without-a-local-host)；
这些结果不能证明存储监听器或云端执行可用。
发布版本和 `main` 的身份验证默认值可能不同。参见[生成应用的安全指南](docs/guide/security.md)。

## 可选功能

见 [Features & Presets](docs/guide/features.md)。`--azd` 生成 `azure.yaml` 服务配置；
`infra/` 中的基础设施预配文件由用户提供。

## 扩展项目

### 添加路由

轻量级路由生成见 [CLI 参考](docs/reference/cli.md#api-add-route)。

### 添加资源

CRUD 资源生成见 [CLI 参考](docs/reference/cli.md#api-add-resource)。

### 添加函数

添加 Blueprint 和测试见[扩展项目](docs/guide/expanding.md)。

### 添加非 HTTP 触发器

参见[扩展流程和试运行](docs/guide/expanding.md)。
升级 CLI 不会更新现有项目。请不要覆盖你的应用，
而是将较新的输出生成到新目录并审查差异；参见[升级或重新生成](docs/guide/security.md)。

## 部署

本地验证后，请按照 [部署到 Azure](docs/deployment.md) 操作。
不要提交 `local.settings.json`，也不要把开发用密钥复制到部署配置中。
此处未验证 Azure 部署和云端身份验证。

## 文档

- [完整文档](https://yeongseon.dev/azure-functions-python/scaffold/)
- [入门指南](docs/guide/getting-started.md)
- [CLI 参考](docs/reference/cli.md)
- [项目结构](docs/guide/project-structure.md)
- [模板](docs/guide/templates.md)
- [故障排除](docs/guide/troubleshooting.md)

## 开发

源码检出的设置和仓库检查见 [Contributing](CONTRIBUTING.md#local-development-quickstart)。
这些与安装已发布的 CLI 并测试生成的应用是分开的。
使用 `make install`、`make doctor`（只读）、`make check-all`、`make docs` 和 `make build`。
对于使用自己解释器的任务，`make install-ci PYTHON=python3.12` 会在该解释器中安装 `dev` 和 `docs` extras，
而不是创建 Hatch 环境。

## 生态系统

属于 Azure Functions Python DX Toolkit。Scaffold 负责生成，而不是运行时行为。
Cookbook 提供可运行的 dogfood 示例。

| 包 | 作用 |
|----|------|
| [azure-functions-openapi-python](https://github.com/yeongseon/azure-functions-openapi-python) | OpenAPI 规范生成和 Swagger UI |
| [azure-functions-validation-python](https://github.com/yeongseon/azure-functions-validation-python) | 请求/响应验证和序列化 |
| [azure-functions-db-python](https://github.com/yeongseon/azure-functions-db-python) | 基于 SQLAlchemy 的数据库辅助工具：基于轮询的伪触发器以及输入/输出/客户端注入 |
| [azure-functions-langgraph-python](https://github.com/yeongseon/azure-functions-langgraph-python) | 适用于 Azure Functions 的 LangGraph 部署适配器 |
| **azure-functions-scaffold-python** | 项目脚手架 CLI |
| [azure-functions-logging-python](https://github.com/yeongseon/azure-functions-logging-python) | 结构化日志和可观测性 |
| [azure-functions-doctor-python](https://github.com/yeongseon/azure-functions-doctor-python) | 部署前诊断 CLI |
| [azure-functions-cookbook-python](https://github.com/yeongseon/azure-functions-cookbook-python) | 使用该工具包的可运行示例 |

## 面向 AI 编码助手

简明的 CLI 上下文见 [llms.txt](llms.txt)，完整的命令、选项和工作流参考见 [llms-full.txt](llms-full.txt)。
特定版本的选项请查看已安装 CLI 的帮助。

## 贡献

设置和贡献流程见 [Contributing](CONTRIBUTING.md)。
欢迎新人：可浏览 [good first issue](https://github.com/yeongseon/azure-functions-scaffold-python/labels/good%20first%20issue)
和 [help wanted](https://github.com/yeongseon/azure-functions-scaffold-python/labels/help%20wanted)，
即使这些列表为空，也欢迎提出小的文档改进建议。

## 免责声明

这个独立的社区项目与 Microsoft 无隶属关系，未获 Microsoft 认可，也不由 Microsoft 维护。
Azure 和 Azure Functions 是 Microsoft 的商标。

## 许可证

[MIT](LICENSE)
