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

他の言語: [English](README.md) | [한국어](README.ko.md) | [简体中文](README.zh-CN.md)

> ℹ️ この翻訳はコミュニティによる参考用であり、最新の [English README](README.md) より古い場合があります。正確な最新情報は英語版を参照してください。

プロダクションレベルの Azure Functions Python v2 プロジェクトのためのスキャフォールディング CLI.

Python バージョンサポート: Azure Functions では 3.11-3.14 が GA です。詳しくは [Python バージョンサポート](docs/guide/configuration.md#python-version-support) を参照してください。

## なぜ `func init` ではなく `afs new` を使うのか？

`afs new` は [Azure Functions Core Tools](https://learn.microsoft.com/azure/azure-functions/functions-run-local) の代替ではなく、それらを補完するものです。状況に合わせて最適な方を選択してください。

| 項目 | `func init` + `func new` (公式) | `afs new` (本プロジェクト) |
|---|---|---|
| メンテナンス | Microsoft | コミュニティ |
| スコープ | 最小限の Functions スケルトン | 意見を反映した、プロダクション志向のスターター |
| プロジェクト構成 | 基本的な `function_app.py` + `host.json` | 階層型: `app/functions/`, `app/services/`, `app/schemas/`, テスト, CI |
| 認証の既定値 | `AuthLevel.ANONYMOUS` | `AuthLevel.ANONYMOUS` (Webhook 用の HMAC 検証コードを含む) |
| ロギング | `logging` 標準ライブラリ | `azure-functions-logging` 構造化 JSON ロギング設定済み |
| 可観測性 | なし | オプションの `azure-functions-doctor` ヘルスチェック |
| OpenAPI | なし | オプションの `azure-functions-openapi` Swagger UI |
| バリデーション | なし | オプションの `azure-functions-validation` (Pydantic) |
| テスト構成 | なし | `pytest` 設定 + サンプルテスト |
| CI | なし | GitHub Actions ワークフロー生成 |
| テンプレート | トリガーごとの空関数 | トリガー + ビジネスパターンテンプレート (HTTP CRUD, Webhook, ワーク等) |
| 再入可能性 | 一回限り | `afs api add`, `afs advanced add` 等で既存プロジェクトを拡張可能 |
| ロックイン | なし | コード生成方式; スキャフォールディング後に `afs` への実行時依存なし |

**`func init` を選ぶべきケース:** 最小限の構成から始めたい場合、Microsoft の公式チュートリアルに従う場合、または Azure Functions のドキュメントと同じレイアウトが必要な場合。

**`afs new` を選ぶべきケース:** 構造化ロギング、適切な認証の既定値、階層化された構成、CI 設定などが最初から含まれたプロジェクトを望み、後から `afs api add` 等で拡張したい場合。

`func init` で始めてから手動で移行することも可能です。`afs new` は利用者を拘束しません。生成されるプロジェクトは標準的な Azure Functions Python コードであり、この CLI への実行時の依存関係はありません。

## なぜこのツールを使うのか

新しい Azure Functions プロジェクトを始めるには、ボイラープレートの設定が必要です: `host.json`、`function_app.py`、ディレクトリ構造、ツール設定、テスト。`azure-functions-scaffold` は一つのコマンドでプロダクションレベルのプロジェクトレイアウトを生成し、最初からビジネスロジックに集中できるようにします。

```mermaid
flowchart LR
    Dev(["開発者"])
    CLI["afs new my-api"]
    T["テンプレート"]
    P["生成されたプロジェクト"]
    VAL["azure-functions-validation"]

    Dev --> CLI
    CLI --> T
    T --> P
    CLI --> VAL
    VAL --> P
```

## スコープ

- Azure Functions Python **v2 プログラミングモデル**
- デコレータベースの `func.FunctionApp()` アプリケーション
- CLI 駆動のプロジェクト生成と拡張
- HTTP、Timer、Queue、Blob、Service Bus、Event Hub、Cosmos DB、Durable Functions、AI (Azure OpenAI)、LangGraph トリガー用テンプレート

このツールはプロジェクトスキャフォールドを生成します。ランタイムライブラリは提供**しません**。

## 機能

- 意図中心の生成コマンド: `afs api new`、`afs worker <trigger>`、`afs ai agent`
- プロジェクト拡張コマンド: `afs api add`、`afs advanced add`
- オプション統合: `--with-openapi`、`--with-validation`、`--with-doctor`
- プリセットツーリングレベル: `--preset minimal|standard|strict`
- パワーユーザー向けの詳細フラグ制御: `afs advanced new`
- ショートエイリアス: `afs` を `azure-functions-scaffold` の代わりに使用可能

## インストール

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install azure-functions-scaffold
```

## クイックスタート

次の 4 ステップでローカル HTTP 関数を作成して実行します:

1. CLI をインストールします。
2. 新しいプロジェクトを生成します。
3. プロジェクトの依存関係をインストールします。
4. ローカル Functions ランタイムを起動します。

```bash
afs api new my-api --python-version 3.11
cd my-api
python -m pip install -e .
```

PyPI 0.9.1、Python 3.11、Core Tools 4.8.0 で確認済みです。`main` の未リリース
変更は含みません。HTTP ヘルスチェック専用として、次の内容を
`local.settings.json` に保存してください。秘密情報とこのファイルはコミットしないでください。

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "",
    "FUNCTIONS_WORKER_RUNTIME": "python"
  }
}
```

Core Tools v4 が必要です。未インストールの場合、HTTP 実行は確認できません。
ストレージを使うワーカーには上記の設定を流用しないでください。
詳細は[英語の開始ガイド](docs/guide/getting-started.md)を参照してください。

```bash
func start
```

ブラウザで `http://localhost:7071/api/health` を開いてください。

期待されるレスポンス:

```json
{"status": "ok"}
```

プロジェクト名は英数字で始める必要があり、使用できるのは文字、数字、
ハイフン、アンダースコアのみです。

## 生成される構成

生成されるレイアウトは、トリガーバインディング、ビジネスロジック、共有ランタイムの
関心事、テストを分離し、`function_app.py` にすべてを結合せずにチームが
エンドポイントを拡張できるようにします。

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

このレイアウトが機能する理由:

- トリガー固有のコードは `app/functions` に置きます。
- 再利用可能なビジネスルールは `app/services` に置きます。
- モデル契約は `app/schemas` に置きます。
- 可観測性とランタイムヘルパーは `app/core` に置きます。
- 統合チェックは `tests` に置きます。

## テンプレート

| テンプレート | コマンド | 用途 |
| --- | --- | --- |
| http | `afs api new my-api` | REST API、Webhook |
| timer | `afs worker timer my-job` | スケジュールタスク、Cron |
| queue | `afs worker queue my-worker` | メッセージ処理 (Azurite) |
| blob | `afs worker blob my-blob` | ファイル処理 (Azurite) |
| servicebus | `afs worker servicebus my-bus` | エンタープライズメッセージング |
| eventhub | `afs worker eventhub my-hub` | 高スループットイベントストリーム取り込み |
| cosmosdb | `afs advanced new --template cosmosdb my-processor` | Cosmos DB 変更フィード処理 |
| durable | `afs advanced new --template durable my-workflow` | オーケストレーションワークフロー |
| ai | `afs advanced new --template ai my-ai-api` | Azure OpenAI チャット完了エンドポイント |

注: `afs` は `azure-functions-scaffold` の短縮形です。どちらも利用できます。

テンプレートの既定値:

- `http`: ヘルスチェックエンドポイントとWebhookレシーバー（HMAC署名検証付き）。
- `timer`: NCRONTAB 式設定を使用するスケジュールトリガー。
- `queue`: ローカル Azurite 開発向けに準備された Storage Queue トリガー。
- `blob`: ファイル取り込みパイプライン向け Blob トリガースキャフォールド。
- `servicebus`: 開発用プレースホルダー付きの Service Bus トリガースキャフォールド。
- `eventhub`: 高スループットのイベントストリーム用に `EventHubConnection` を使用する Event Hub トリガースキャフォールド。
- `cosmosdb`: `CosmosDBConnection` とリースコンテナを使用する Cosmos DB 変更フィードプロセッサー。
- `durable`: HTTP スターター、オーケストレーター、アクティビティ例を含む Durable Functions スキャフォールド (Azurite 必須)。
- `ai`: `AZURE_OPENAI_ENDPOINT`、`AZURE_OPENAI_API_KEY`、`AZURE_OPENAI_DEPLOYMENT` 設定が必要な Azure OpenAI チャットエンドポイント。

## オプション機能

- `--with-openapi` - Swagger UI + OpenAPI 仕様エンドポイント
- `--with-validation` - Pydantic リクエスト/レスポンス検証
- `--with-doctor` - ヘルスチェック診断
- `--azd` - `azure.yaml` のサービス構成を生成します。`infra/` のプロビジョニングファイルはユーザーが用意します。
- `--with-db` - データベースバインディング (SQLAlchemy) *(計画 — CLIでは未対応)*
- `--preset minimal|standard|strict` - ツーリングレベル

意図中心コマンドは一般的な機能構成を事前選択します。フラグを直接制御したい場合は `afs advanced new <name>` を使用してください。

組み合わせ例:

```bash
afs api new --help
afs advanced new --help
```

`--preset` と機能選択オプションは `afs advanced new` で指定します。

## プロジェクトの拡張

既存のスキャフォールド済みプロジェクトに関数を追加します:

```bash
afs api add get-user --project-root ./my-api
afs advanced add timer cleanup --project-root ./my-api
afs advanced add queue sync-jobs --project-root ./my-api
afs advanced add blob ingest-reports --project-root ./my-api
afs advanced add servicebus process-events --project-root ./my-api
```

ファイルを書き込む前に追加内容をプレビューします:

```bash
afs advanced add servicebus process-events --project-root ./my-api --dry-run
```

一般的な拡張フロー:

1. `afs api add <name>` または `afs advanced add <trigger> <name>` でトリガーを追加します。
2. `app/services` 配下にビジネスロジックを実装します。
3. 必要に応じて `app/schemas` の契約を更新します。
4. `tests` のテストを追加または更新します。

## デプロイ

```bash
func azure functionapp publish <APP_NAME>
```

公開前の確認:

- 本番接続に必要なアプリ設定を構成します。
- `host.json` と関数の認証レベルを確認します。
- プロジェクトのチェック（`pytest`、lint、format）を実行します。
- `func start` でローカル起動を確認します。

## ドキュメント

- 全文書: [yeongseon.dev/azure-functions-python/scaffold](https://yeongseon.dev/azure-functions-python/scaffold/)
- Python バージョンサポート: [`docs/guide/configuration.md#python-version-support`](docs/guide/configuration.md#python-version-support)
- はじめに: [`docs/guide/getting-started.md`](docs/guide/getting-started.md)
- CLI リファレンス: [`docs/reference/cli.md`](docs/reference/cli.md)
- プロジェクト構成: [`docs/guide/project-structure.md`](docs/guide/project-structure.md)
- テンプレート: [`docs/guide/templates.md`](docs/guide/templates.md)
- トラブルシューティング: [`docs/guide/troubleshooting.md`](docs/guide/troubleshooting.md)

## 開発

正規のエントリポイントとして Makefile コマンドを使用します:

```bash
make install
make check-all
make docs
make build
```

## エコシステム

このパッケージは **Azure Functions Python DX Toolkit** の一部です。

**設計原則:** `azure-functions-scaffold` はプロジェクト生成とテンプレート展開を担当します。ランタイムライブラリは提供せず — ランタイムの動作は [`azure-functions-openapi`](https://github.com/yeongseon/azure-functions-openapi-python)（API ドキュメントとスペック生成）、[`azure-functions-validation`](https://github.com/yeongseon/azure-functions-validation-python)（リクエスト/レスポンスのバリデーション）、[`azure-functions-langgraph`](https://github.com/yeongseon/azure-functions-langgraph-python)（LangGraph ランタイムの公開）に属します。

| パッケージ | 役割 |
|---------|------|
| [azure-functions-openapi-python](https://github.com/yeongseon/azure-functions-openapi-python) | OpenAPI スペック生成と Swagger UI |
| [azure-functions-validation-python](https://github.com/yeongseon/azure-functions-validation-python) | リクエスト/レスポンスのバリデーションとシリアライズ |
| [azure-functions-db-python](https://github.com/yeongseon/azure-functions-db-python) | SQLAlchemy ベースの DB 統合ヘルパー（ポーリングベースの擬似トリガー、入力/出力/クライアント注入） |
| [azure-functions-langgraph-python](https://github.com/yeongseon/azure-functions-langgraph-python) | Azure Functions 向け LangGraph デプロイアダプター |
| **azure-functions-scaffold-python** | プロジェクトスキャフォールディング CLI |
| [azure-functions-logging-python](https://github.com/yeongseon/azure-functions-logging-python) | 構造化ロギングと可観測性 |
| [azure-functions-doctor-python](https://github.com/yeongseon/azure-functions-doctor-python) | デプロイ前診断 CLI |
| [azure-functions-cookbook-python](https://github.com/yeongseon/azure-functions-cookbook-python) | ドッグフード例 — ツールキット全体を活用する実行可能なレシピ |

## 免責事項

このプロジェクトは独立したコミュニティプロジェクトであり、Microsoft とは提携しておらず、
Microsoft による承認または保守の対象ではありません。

Azure および Azure Functions は Microsoft Corporation の商標です。

## ライセンス

MIT
