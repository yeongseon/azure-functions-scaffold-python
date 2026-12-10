# Azure Functions Scaffold

其他语言: [English](README.md) | [한국어](README.ko.md) | [日本語](README.ja.md)

> ℹ️ 本翻译由社区维护，仅供参考，可能落后于最新的 [English README](README.md)。请以英文版为准。

用于生成 Azure Functions Python v2 项目的 CLI。生成后由你拥有和修改代码。
它不负责托管、创建 Azure 资源或提供生产环境安全保障。

## 安装

使用 Python 3.11–3.14，以下示例以 3.11 为准：

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install azure-functions-scaffold
```

Windows PowerShell 使用 `.venv\Scripts\Activate.ps1` 激活。
已使用公开发布的 PyPI **0.9.1**、Python 3.11.15 验证；不包含 `main` 中的未发布更改。

## 快速开始

```bash
afs api new my-api --python-version 3.11
cd my-api
python -m pip install -e '.[dev]'
python -m pytest -q
```

生成摘要：`http`、`strict`、Python `3.11`、`openapi, validation, doctor`。
未修改的启动项目测试结果为 **10 passed**。
生成和测试不需要 Azure 账户。生成命令不会安装依赖项或启动宿主。
项目名必须以字母或数字开头，且只能包含字母、数字、连字符或下划线。
使用 `afs api new --help` 查看选项；预设和功能标志见 `afs advanced new --help`。

HTTP 运行需要 [Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)。
将以下内容保存到 `my-api/local.settings.json`，不要提交此文件：

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "",
    "FUNCTIONS_WORKER_RUNTIME": "python"
  }
}
```

此设置**仅用于 HTTP 健康检查**，不要用于依赖存储的工作进程。
若保留生成示例中的 `UseDevelopmentStorage=true`，请先启动 Azurite。
健康检查不需要 Webhook 密钥或 Azure 凭据。本地请求默认不强制要求函数密钥。
在已激活的环境中，从项目目录运行：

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

已用 Core Tools 4.8.0 在端口 7097 重新验证。`/api/docs`、`/api/openapi.json`、
`/api/openapi.yaml` 也返回 200。没有 Core Tools 时只能验证测试，不能确认 HTTP 执行。
未验证 Azure 部署或云端身份验证。完整流程见[英文入门指南](docs/guide/getting-started.md)。

## 为什么使用 `afs new` 而不是 `func init`？

需要最小官方结构或遵循 Microsoft 教程时选择 `func init`。
需要分层代码、日志、测试和 API 集成时选择 scaffold。
GitHub Actions 通过 `--github-actions` 选择启用。[对比](README.md#why-afs-new-instead-of-func-init)。

## 为什么使用它

减少重复配置，自己维护生成代码。[英文概述](README.md)。

## 范围

生成和扩展 Python v2 项目。[支持版本](docs/guide/configuration.md#python-version-support)。

## 功能

集成和工具选项见 [Features & Presets](docs/guide/features.md)。
`afs` 是 `azure-functions-scaffold` 的简短别名。参见 [CLI 参考](docs/reference/cli.md)。

## 生成结果

HTTP 启动项目分离 `app/functions/`, `app/services/`, `app/schemas/`, `app/core/`，
并包含 `function_app.py`、设置示例、依赖项和测试。参见[已验证的完整结构及各层职责](docs/guide/project-structure.md#tree-view)。

## 模板

`http`, `timer`, `queue`, `blob`, `servicebus`, `eventhub`, `cosmosdb`, `durable`,
`ai`, `langgraph` 的命令及服务要求统一维护于 [Templates](docs/guide/templates.md)。
发布版本和 `main` 的身份验证默认值可能不同。参见[生成应用的安全指南](docs/guide/security.md)。

## 可选功能

见 [Features & Presets](docs/guide/features.md)。`--azd` 生成 `azure.yaml`；
`infra/` 中的基础设施预配文件由用户提供。

## 扩展项目

见[扩展与预览](docs/guide/expanding.md)。升级 CLI 不会修改现有项目。
可选择添加[路由](docs/reference/cli.md#api-add-route)、[CRUD 资源](docs/reference/cli.md#api-add-resource)、
[函数和非 HTTP 触发器](docs/guide/expanding.md#add-commands)，或[只预览而不写入文件](docs/guide/expanding.md#dry-run)。
请生成到新目录并比较差异。[重新生成与安全](docs/guide/security.md)。

## 部署

本地验证后遵循[部署指南](docs/deployment.md)。不要提交密钥。
请检查[部署前清单](docs/guide/deploying.md)。未验证 Azure 部署或云端身份验证。

## 文档

[文档网站](https://yeongseon.dev/azure-functions-python/scaffold/) ·
[CLI 参考](docs/reference/cli.md) · [故障排除](docs/guide/troubleshooting.md)

[入门指南](docs/guide/getting-started.md) · [项目结构](docs/guide/project-structure.md) · [模板](docs/guide/templates.md)

## 开发

源码开发见 [Contributing](CONTRIBUTING.md)。

## 生态系统

见[英文概述](README.md#ecosystem)。本 CLI 不提供运行时库。

## 免责声明

本项目与 Microsoft 无隶属关系，也不由 Microsoft 维护。
Azure 和 Azure Functions 是 Microsoft 的商标。

## 许可证

[MIT](LICENSE)
