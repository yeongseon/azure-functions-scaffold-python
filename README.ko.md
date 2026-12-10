# Azure Functions Scaffold

다른 언어: [English](README.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md)

> ℹ️ 이 번역은 커뮤니티가 관리하는 참고용 문서로, 최신 [English README](README.md)보다 뒤처질 수 있습니다. 정확한 최신 정보는 영어 원문을 기준으로 하세요.

Azure Functions Python v2 프로젝트를 생성하는 CLI입니다. 생성된 코드는 직접 수정하고
소유합니다. 호스팅, Azure 리소스 생성, 프로덕션 보안을 대신하지 않습니다.

## 설치

Python 3.11–3.14를 사용하세요. 아래 예시는 3.11 기준입니다.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install azure-functions-scaffold
```

Windows PowerShell에서는 `.venv\Scripts\Activate.ps1`로 활성화하세요.
게시된 PyPI **0.9.1**, Python 3.11.15로 확인했습니다. `main`의 미출시 변경은 포함하지 않습니다.

## 빠른 시작

```bash
afs api new my-api --python-version 3.11
cd my-api
python -m pip install -e '.[dev]'
python -m pytest -q
```

생성 요약: `http`, `strict`, Python `3.11`, `openapi, validation, doctor`.
수정하지 않은 스타터의 테스트 결과는 **10 passed**입니다.
Azure 계정 없이 생성하고 테스트할 수 있습니다. 생성 명령은 의존성을 설치하거나 호스트를 시작하지 않습니다.
프로젝트 이름은 영숫자로 시작하고 문자, 숫자, 하이픈, 밑줄만 포함해야 합니다.
`afs api new --help`로 옵션을 확인하세요. 프리셋과 기능 플래그는 `afs advanced new --help`에서 확인합니다.

HTTP 실행에는 [Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)가 필요합니다.
`my-api/local.settings.json`에 다음 내용을 저장하고 커밋하지 마세요:

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "",
    "FUNCTIONS_WORKER_RUNTIME": "python"
  }
}
```

위 설정은 **HTTP 상태 확인 전용**이며 스토리지 워커에 사용하면 안 됩니다.
생성된 예시의 `UseDevelopmentStorage=true`를 유지한다면 Azurite를 먼저 실행하세요.
상태 확인에는 웹훅 비밀 값이나 Azure 자격 증명이 필요하지 않습니다. 로컬 요청은 기본적으로 함수 키를 강제하지 않습니다.
활성 환경의 프로젝트 디렉터리에서 실행합니다:

```bash
func start
```

다른 터미널에서:

```bash
curl "http://localhost:7071/api/health"
```

예상 결과: HTTP **200**, `Content-Type: application/json`:

```json
{"status": "ok"}
```

Core Tools 4.8.0, 포트 7097에서 재확인했습니다. `/api/docs`, `/api/openapi.json`,
`/api/openapi.yaml`도 200을 반환했습니다. Core Tools가 없으면 테스트만 확인할 수 있습니다.
Azure 배포와 클라우드 인증은 검증하지 않았습니다. 전체 절차는 [영문 시작 가이드](docs/guide/getting-started.md)를 참고하세요.

## 왜 `func init` 대신 `afs new`를 사용해야 할까?

최소 공식 구조나 Microsoft 튜토리얼을 원하면 `func init`을 선택하세요.
계층형 코드, 로깅, 테스트와 API 통합을 원하면 scaffold를 선택하세요.
GitHub Actions는 `--github-actions`로 선택합니다. [비교](README.md#why-afs-new-instead-of-func-init).

## 왜 사용해야 할까

반복 설정을 줄이고 생성된 코드를 직접 관리합니다. [영문 개요](README.md).

## 범위

Python v2 프로젝트 생성과 확장. [지원 버전](docs/guide/configuration.md#python-version-support).

## 기능

통합과 도구 선택은 [Features & Presets](docs/guide/features.md)를 참고하세요.
`afs`는 `azure-functions-scaffold`의 짧은 별칭입니다. [CLI 참조](docs/reference/cli.md).

## 생성 결과

HTTP 스타터는 `app/functions/`, `app/services/`, `app/schemas/`, `app/core/`를 분리하며
`function_app.py`, 설정 예시, 의존성과 테스트를 포함합니다. [검증된 전체 구조와 계층별 역할](docs/guide/project-structure.md#tree-view).

## 템플릿

`http`, `timer`, `queue`, `blob`, `servicebus`, `eventhub`, `cosmosdb`, `durable`,
`ai`, `langgraph`의 명령과 서비스 요구 사항은 [Templates](docs/guide/templates.md)에서 관리합니다.
게시 버전과 `main`의 인증 기본값은 다를 수 있습니다. [생성 앱 보안](docs/guide/security.md).

## 선택 기능

[Features & Presets](docs/guide/features.md). `--azd`는 `azure.yaml`만 생성하며
`infra/`의 프로비저닝 파일은 사용자가 제공합니다.

## 프로젝트 확장

[확장과 미리 보기](docs/guide/expanding.md). CLI 업그레이드는 기존 앱을 변경하지 않습니다.
[라우트](docs/reference/cli.md#api-add-route), [CRUD 리소스](docs/reference/cli.md#api-add-resource),
[함수와 비 HTTP 트리거](docs/guide/expanding.md#add-commands), [파일 변경 없는 미리 보기](docs/guide/expanding.md#dry-run)를 구분해서 선택하세요.
새 디렉터리에 생성하고 차이를 검토하세요. [보안과 재생성](docs/guide/security.md).

## 배포

로컬 검증 후 [배포 가이드](docs/deployment.md)를 따르세요. 비밀 값은 커밋하지 마세요.
[배포 전 점검](docs/guide/deploying.md)을 확인하세요. Azure 배포와 클라우드 인증은 검증하지 않았습니다.

## 문서

[문서 사이트](https://yeongseon.dev/azure-functions-python/scaffold/) ·
[CLI 참조](docs/reference/cli.md) · [문제 해결](docs/guide/troubleshooting.md)

[시작 가이드](docs/guide/getting-started.md) · [프로젝트 구조](docs/guide/project-structure.md) · [템플릿](docs/guide/templates.md)

## 개발

소스 체크아웃 개발은 [Contributing](CONTRIBUTING.md)을 참고하세요.

## 에코시스템

[영문 개요](README.md#ecosystem). 이 CLI는 런타임 라이브러리가 아닙니다.

## 면책 조항

Microsoft와 제휴하거나 Microsoft가 유지관리하는 프로젝트가 아닙니다.
Azure 및 Azure Functions는 Microsoft의 상표입니다.

## 라이선스

[MIT](LICENSE)
