# Azure Functions Scaffold

他の言語: [English](README.md) | [한국어](README.ko.md) | [简体中文](README.zh-CN.md)

> ℹ️ この翻訳はコミュニティによる参考用であり、最新の [English README](README.md) より古い場合があります。正確な最新情報は英語版を参照してください。

階層化された Azure Functions Python v2 スターターを生成し、そのコードを自分で所有・編集します。
素の関数ではなく、設定済みのログ、API 統合、テストが必要なら scaffold を選んでください。
CLI はコードを生成するだけで、アプリのホスティングや本番環境向けのセキュリティ確保は行いません。
最小の公式スケルトンが必要な場合は、Microsoft の Core Tools を使用してください。

## インストール

Python 3.11–3.14 を使用してください。以下は 3.11 の例です。

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install azure-functions-scaffold
```

Windows PowerShell では `.venv\Scripts\Activate.ps1` で有効化します。
ソースチェックアウトではなく、公開済みの最新 **PyPI 0.10.0** で確認しました。
リポジトリの `main` には未リリースの変更が含まれるため、インストールした出力を確認してください。
Python 3.10 では古いパッケージが解決されるため、サポートされるインタープリターを使用してください。

## クイックスタート

HTTP API を生成してテストを実行します。Azure アカウントは不要です:

```bash
afs api new my-api --python-version 3.11
cd my-api
python -m pip install -e '.[dev]'
python -m pytest -q
```

生成結果の概要: `http`、`strict`、Python `3.11`、`openapi, validation, doctor`。
未変更の公開版スターターのテスト結果は **15 passed** です。
生成コマンドは依存関係をインストールせず、ホストも起動しません。
プロジェクト名は英数字で始め、文字、数字、ハイフン、アンダースコアのみを使用します。
オプションは `afs api new --help` で確認してください。プリセットと機能フラグは `afs api new` ではなく `afs advanced new --help` にあります。
[コマンドとオプションのリファレンス](docs/reference/cli.md#command-overview)も参照してください。

実際の HTTP リクエストには [Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local) をインストールしてください。
`my-api/local.settings.json` に以下を保存し、コミットしないでください:

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "",
    "FUNCTIONS_WORKER_RUNTIME": "python"
  }
}
```

これは **HTTP ヘルスチェック専用**です。ワーカーには使用しないでください。
生成された例ではかわりに Azurite を選択します。`UseDevelopmentStorage=true` のままにする場合は Azurite を先に起動してください。
ヘルスチェックに Webhook シークレットや Azure 資格情報は不要です。
環境を有効にした状態で、`my-api/` からホストを起動します:

```bash
func start
```

別のターミナルで:

```bash
curl "http://localhost:7071/api/health"
```

期待される結果: HTTP **200**、`Content-Type: application/json`:

```json
{"status": "ok"}
```

ポート競合を避けるため、Python 3.11.15 と Core Tools 4.8.0 でポート 7097 を使って再確認しました。
Core Tools がない場合、テストとインポートは通っても HTTP 実行は未検証のままです。
ローカル要求では既定で関数キーが強制されません。
詳細な手順、API URL、検証範囲は[開始ガイド](docs/guide/getting-started.md)にまとめています。

## なぜ `func init` ではなく `afs new` を使うのか？

- Microsoft が保守する最小のスケルトンが必要な場合や、公式の Azure Functions チュートリアルにそのまま従う場合は **`func init`** を選びます。
- 階層型コード、構造化ログ、サンプルテスト、あらかじめ選択された OpenAPI・validation・Doctor 統合が必要な場合は **scaffold** を選びます。
  GitHub Actions は `--github-actions` で選択します。

`afs new` は `afs api new` のショートカットであり、Core Tools の代替ではありません。
依存関係とツールを減らしたい場合は、[HTTP スターターとプリセット](docs/guide/templates.md#choosing-an-http-starter)を比較してください。
生成されたプロジェクトは、この CLI にランタイム依存しません。

## なぜこのツールを使うのか

`host.json`、`function_app.py`、アプリケーションのディレクトリ、ツールの設定にかかる時間を減らします。
デプロイ前に、生成されたコードを確認して調整してください。

## スコープ

Azure Functions Python **v2 プログラミングモデル**のプロジェクト生成と拡張。[Python のサポート対象](docs/guide/configuration.md#python-version-support)。

## このパッケージが行わないこと

インフラのプロビジョニング、ID の構成、本番環境向けの認可、ランタイム統合の実装は行いません。[セキュリティガイド](docs/guide/security.md)を参照してください。

## 機能

統合とツールの選択は [Features & Presets](docs/guide/features.md)、コマンドは [CLI リファレンス](docs/reference/cli.md) を参照してください。
`afs` は `azure-functions-scaffold` の短い別名です。

## 生成される構成

HTTP スターターは `app/functions/`, `app/services/`, `app/schemas/`, `app/core/` を分離し、
`function_app.py`、設定例、依存関係とテストを含みます。[検証済みの全体構成](docs/guide/project-structure.md#tree-view)。

## テンプレート

[Templates ガイド](docs/guide/templates.md)が `http`, `timer`, `queue`, `blob`, `servicebus`, `eventhub`, `cosmosdb`, `durable`,
`ai`, `langgraph` のコマンドとサービス要件をまとめた正式なカタログです。
公開版の HTTP と timer のテスト/インポート結果は[開始ガイド](docs/guide/getting-started.md#validate-without-a-local-host)を参照してください。
これらはストレージリスナーやクラウド実行を保証するものではありません。
公開版と `main` では認証の既定値が異なる場合があります。[生成アプリのセキュリティ](docs/guide/security.md)。

## オプション機能

[Features & Presets](docs/guide/features.md) を参照してください。`--azd` は `azure.yaml` サービス設定を生成します。
`infra/` のプロビジョニングファイルは利用者が用意します。

## プロジェクトの拡張

### ルートの追加

軽量なルート生成は [CLI リファレンス](docs/reference/cli.md#api-add-route)を参照してください。

### リソースの追加

CRUD リソースの生成は [CLI リファレンス](docs/reference/cli.md#api-add-resource)を参照してください。

### 関数の追加

Blueprint とテストの追加は[プロジェクトの拡張](docs/guide/expanding.md)を参照してください。

### 非 HTTP トリガーの追加

[拡張の手順とドライラン](docs/guide/expanding.md)を参照してください。
CLI を更新しても既存のプロジェクトは更新されません。アプリを上書きせず、
新しいディレクトリに最新の出力を生成して差分を確認してください。[アップグレードと再生成](docs/guide/security.md)。

## デプロイ

ローカル検証後に [Azure へのデプロイ](docs/deployment.md)に従ってください。
`local.settings.json` をコミットしたり、開発用のシークレットをデプロイ設定にコピーしたりしないでください。
Azure デプロイとクラウド認証はここでは検証していません。

## ドキュメント

- [ドキュメント全体](https://yeongseon.dev/azure-functions-python/scaffold/)
- [開始ガイド](docs/guide/getting-started.md)
- [CLI リファレンス](docs/reference/cli.md)
- [プロジェクト構成](docs/guide/project-structure.md)
- [テンプレート](docs/guide/templates.md)
- [トラブルシューティング](docs/guide/troubleshooting.md)

## 開発

ソースチェックアウトのセットアップとリポジトリのチェックは [Contributing](CONTRIBUTING.md#local-development-quickstart) を参照してください。
これらは、公開済み CLI のインストールや生成アプリのテストとは別のものです。
`make install`、`make doctor`（読み取り専用）、`make check-all`、`make docs`、`make build` を使用します。
独自のインタープリターを使うジョブでは、`make install-ci PYTHON=python3.12` が Hatch 環境を作成する代わりに、
そのインタープリターに `dev` と `docs` の extras をインストールします。

## エコシステム

Azure Functions Python DX Toolkit の一部です。Scaffold が担当するのは生成であり、ランタイムの動作ではありません。
Cookbook は実行可能な dogfood の例を提供します。

| パッケージ | 役割 |
|-----------|------|
| [azure-functions-openapi-python](https://github.com/yeongseon/azure-functions-openapi-python) | OpenAPI 仕様の生成と Swagger UI |
| [azure-functions-validation-python](https://github.com/yeongseon/azure-functions-validation-python) | リクエスト/レスポンスの検証とシリアライズ |
| [azure-functions-db-python](https://github.com/yeongseon/azure-functions-db-python) | SQLAlchemy ベースの DB ヘルパー: ポーリング方式の疑似トリガーと入力/出力/クライアントの注入 |
| [azure-functions-langgraph-python](https://github.com/yeongseon/azure-functions-langgraph-python) | Azure Functions 向け LangGraph デプロイアダプター |
| **azure-functions-scaffold-python** | プロジェクトスキャフォールド CLI |
| [azure-functions-logging-python](https://github.com/yeongseon/azure-functions-logging-python) | 構造化ログとオブザーバビリティ |
| [azure-functions-doctor-python](https://github.com/yeongseon/azure-functions-doctor-python) | デプロイ前の診断 CLI |
| [azure-functions-cookbook-python](https://github.com/yeongseon/azure-functions-cookbook-python) | ツールキットを使った実行可能なレシピ |

## AI コーディングアシスタント向け

簡潔な CLI コンテキストは [llms.txt](llms.txt)、コマンド、オプション、ワークフローの完全なリファレンスは [llms-full.txt](llms-full.txt) を参照してください。
バージョン固有のオプションは、インストール済み CLI のヘルプで確認してください。

## コントリビュート

セットアップとコントリビューションの手順は [Contributing](CONTRIBUTING.md) を参照してください。
初めての方も歓迎します。[good first issue](https://github.com/yeongseon/azure-functions-scaffold-python/labels/good%20first%20issue) と
[help wanted](https://github.com/yeongseon/azure-functions-scaffold-python/labels/help%20wanted) を見るか、
それらの一覧が空でも、ドキュメントの小さな改善を提案してください。

## 免責事項

この独立したコミュニティプロジェクトは、Microsoft と提携しておらず、Microsoft による承認や保守を受けていません。
Azure と Azure Functions は Microsoft の商標です。

## ライセンス

[MIT](LICENSE)
