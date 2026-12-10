# Azure Functions Scaffold

他の言語: [English](README.md) | [한국어](README.ko.md) | [简体中文](README.zh-CN.md)

> ℹ️ この翻訳はコミュニティによる参考用であり、最新の [English README](README.md) より古い場合があります。正確な最新情報は英語版を参照してください。

Azure Functions Python v2 プロジェクトを生成する CLI です。生成したコードは自分で
所有・編集します。ホスティング、Azure リソースの作成、本番環境のセキュリティは提供しません。

## インストール

Python 3.11–3.14 を使用してください。以下は 3.11 の例です。

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install azure-functions-scaffold
```

Windows PowerShell では `.venv\Scripts\Activate.ps1` で有効化します。
公開済み PyPI **0.9.1**、Python 3.11.15 で確認済みです。`main` の未リリース変更は含みません。

## クイックスタート

```bash
afs api new my-api --python-version 3.11
cd my-api
python -m pip install -e '.[dev]'
python -m pytest -q
```

生成結果の概要: `http`、`strict`、Python `3.11`、`openapi, validation, doctor`。
未変更のスターターのテスト結果は **10 passed** です。
生成とテストに Azure アカウントは不要です。生成コマンドは依存関係をインストールせず、ホストも起動しません。
プロジェクト名は英数字で始め、文字、数字、ハイフン、アンダースコアのみを使用します。
オプションは `afs api new --help`、プリセットと機能フラグは `afs advanced new --help` で確認してください。

HTTP 実行には [Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local) が必要です。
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

これは **HTTP ヘルスチェック専用**です。ストレージを使うワーカーには使用しないでください。
生成された例の `UseDevelopmentStorage=true` を使う場合は Azurite を先に起動します。
ヘルスチェックに Webhook シークレットや Azure 資格情報は不要です。ローカル要求では既定で関数キーが強制されません。
環境を有効にしたままプロジェクト内で実行します:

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

Core Tools 4.8.0、ポート 7097 で再確認しました。`/api/docs`、`/api/openapi.json`、
`/api/openapi.yaml` も 200 でした。Core Tools がなければテストまでの確認になります。
Azure デプロイとクラウド認証は未検証です。詳細は[英語の開始ガイド](docs/guide/getting-started.md)へ。

## なぜ `func init` ではなく `afs new` を使うのか？

最小の公式構成や Microsoft のチュートリアルには `func init` を選びます。
階層型コード、ログ、テスト、API 統合には scaffold を選びます。
GitHub Actions は `--github-actions` で選択します。[比較](README.md#why-afs-new-instead-of-func-init)。

## なぜこのツールを使うのか

繰り返しの設定を減らし、生成コードを自分で管理します。[英語の概要](README.md)。

## スコープ

Python v2 プロジェクトの生成と拡張。[対応バージョン](docs/guide/configuration.md#python-version-support)。

## 機能

統合とツールの選択は [Features & Presets](docs/guide/features.md) を参照してください。
`afs` は `azure-functions-scaffold` の短い別名です。[CLI リファレンス](docs/reference/cli.md)。

## 生成される構成

HTTP スターターは `app/functions/`, `app/services/`, `app/schemas/`, `app/core/` を分離し、
`function_app.py`、設定例、依存関係とテストを含みます。[検証済みの全体構成と各層の役割](docs/guide/project-structure.md#tree-view)。

## テンプレート

`http`, `timer`, `queue`, `blob`, `servicebus`, `eventhub`, `cosmosdb`, `durable`,
`ai`, `langgraph` のコマンドとサービス要件は [Templates](docs/guide/templates.md) に集約しています。
公開版と `main` では認証の既定値が異なる場合があります。[生成アプリのセキュリティ](docs/guide/security.md)。

## オプション機能

[Features & Presets](docs/guide/features.md)。`--azd` は `azure.yaml` を生成します。
`infra/` のプロビジョニングファイルは利用者が用意します。

## プロジェクトの拡張

[拡張とプレビュー](docs/guide/expanding.md)。CLI の更新は既存アプリを書き換えません。
[ルート](docs/reference/cli.md#api-add-route)、[CRUD リソース](docs/reference/cli.md#api-add-resource)、
[関数と非 HTTP トリガー](docs/guide/expanding.md#add-commands)、[書き込みなしのプレビュー](docs/guide/expanding.md#dry-run)を選べます。
別ディレクトリに生成し差分を確認してください。[再生成時の注意](docs/guide/security.md)。

## デプロイ

ローカル検証後に[デプロイガイド](docs/deployment.md)へ。秘密情報はコミットしないでください。
[デプロイ前チェック](docs/guide/deploying.md)も確認してください。Azure デプロイとクラウド認証は未検証です。

## ドキュメント

[ドキュメントサイト](https://yeongseon.dev/azure-functions-python/scaffold/) ·
[CLI リファレンス](docs/reference/cli.md) · [トラブルシューティング](docs/guide/troubleshooting.md)

[開始ガイド](docs/guide/getting-started.md) · [プロジェクト構成](docs/guide/project-structure.md) · [テンプレート](docs/guide/templates.md)

## 開発

ソースからの開発は [Contributing](CONTRIBUTING.md) を参照してください。

## エコシステム

[英語の概要](README.md#ecosystem)。この CLI はランタイムライブラリではありません。

## 免責事項

Microsoft とは提携しておらず、Microsoft が保守するプロジェクトではありません。
Azure と Azure Functions は Microsoft の商標です。

## ライセンス

[MIT](LICENSE)
