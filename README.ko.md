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

다른 언어: [English](README.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md)

> ℹ️ 이 번역은 커뮤니티가 관리하는 참고용 문서로, 최신 [English README](README.md)보다 뒤처질 수 있습니다. 정확한 최신 정보는 영어 원문을 기준으로 하세요.

프로덕션 수준의 Azure Functions Python v2 프로젝트를 위한 스캐폴딩 CLI.

Python 버전 지원: Azure Functions에서 3.11-3.14는 GA입니다. 자세한 내용은 [Python 버전 지원](docs/guide/configuration.md#python-version-support)을 참고하세요.

## 왜 `func init` 대신 `afs new`를 사용해야 할까?

`afs new`는 [Azure Functions Core Tools](https://learn.microsoft.com/azure/azure-functions/functions-run-local)의 대체제가 아니며, 이를 보완하는 도구입니다. 상황에 맞는 도구를 선택하세요.

| 항목 | `func init` + `func new` (공식) | `afs new` (본 프로젝트) |
|---|---|---|
| 유지관리 | Microsoft | 커뮤니티 |
| 범위 | 최소한의 Functions 스켈레톤 | 의견이 반영된 프로덕션 지향 스타터 |
| 프로젝트 레이아웃 | 기본적인 `function_app.py` + `host.json` | 계층화된 구조: `app/functions/`, `app/services/`, `app/schemas/`, 테스트, CI |
| 기본 인증 | `AuthLevel.ANONYMOUS` | `AuthLevel.ANONYMOUS` (웹훅 HMAC 검증 코드 포함) |
| 로깅 | `logging` 표준 라이브러리 | `azure-functions-logging` 구조화된 JSON 로깅 포함 |
| 관측성 | 없음 | 선택적 `azure-functions-doctor` 상태 확인 |
| OpenAPI | 없음 | 선택적 `azure-functions-openapi` Swagger UI |
| 유효성 검사 | 없음 | 선택적 `azure-functions-validation` (Pydantic) |
| 테스트 스캐폴딩 | 없음 | `pytest` 설정 + 샘플 테스트 |
| CI | 없음 | GitHub Actions 워크플로우 생성 |
| 템플릿 | 트리거별 빈 함수 | 트리거 + 비즈니스 패턴 템플릿 (HTTP CRUD, 웹훅, 큐 워커 등) |
| 재진입성 | 1회성 생성 | `afs api add`, `afs advanced add` 등으로 기존 프로젝트 확장 가능 |
| 종속성 고착 (Lock-in) | 없음 | 코드 생성 방식; 스캐폴딩 후 `afs`에 대한 런타임 종속성 없음 |

**`func init` 선택 시기:** 가장 작은 시작점이 필요하거나, Microsoft 공식 튜토리얼을 따르거나, Azure Functions 문서에 사용된 정확한 레이아웃이 필요한 경우.

**`afs new` 선택 시기:** 구조화된 로깅, 합리적인 인증 기본값, 계층화된 구조, CI 설정 등이 첫 커밋부터 포함된 프로젝트를 원하며, 이후 `afs api add` 등을 통해 확장하고 싶은 경우.

`func init`으로 시작한 후 수동으로 마이그레이션할 수도 있습니다. `afs new`는 사용자를 가두지 않습니다. 생성된 프로젝트는 일반적인 Azure Functions Python 코드이며 이 CLI에 대한 런타임 종속성이 없습니다.

## 왜 사용해야 할까

새로운 Azure Functions 프로젝트를 시작하려면 보일러플레이트 설정이 필요합니다: `host.json`, `function_app.py`, 디렉터리 구조, 도구 설정, 테스트. `azure-functions-scaffold`는 한 번의 명령으로 프로덕션 수준의 프로젝트 레이아웃을 생성하여, 처음부터 비즈니스 로직에 집중할 수 있게 합니다.

```mermaid
flowchart LR
    Dev(["개발자"])
    CLI["afs new my-api"]
    T["템플릿"]
    P["생성된 프로젝트"]
    VAL["azure-functions-validation"]

    Dev --> CLI
    CLI --> T
    T --> P
    CLI --> VAL
    VAL --> P
```

## 범위

- Azure Functions Python **v2 프로그래밍 모델**
- 데코레이터 기반 `func.FunctionApp()` 애플리케이션
- CLI 기반 프로젝트 생성 및 확장
- HTTP, Timer, Queue, Blob, Service Bus, Event Hub, Cosmos DB, Durable Functions, AI (Azure OpenAI), LangGraph 트리거 템플릿

이 도구는 프로젝트 스캐폴드를 생성합니다. 런타임 라이브러리를 제공하지는 **않습니다**.

## 기능

- 의도 중심 생성 명령: `afs api new`, `afs worker <trigger>`, `afs ai agent`
- 프로젝트 확장 명령: `afs api add`, `afs advanced add`
- 선택적 통합: `--with-openapi`, `--with-validation`, `--with-doctor`
- 사전 설정 도구 수준: `--preset minimal|standard|strict`
- 파워 유저를 위한 고급 플래그 제어: `afs advanced new`
- 단축 별칭: `afs`를 `azure-functions-scaffold` 대신 사용 가능

## 설치

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install azure-functions-scaffold
```

## 빠른 시작

다음 4단계 흐름으로 로컬 HTTP 함수를 생성하고 실행하세요:

1. CLI를 설치합니다.
2. 새 프로젝트를 생성합니다.
3. 프로젝트 의존성을 설치합니다.
4. 로컬 Functions 런타임을 시작합니다.

```bash
afs api new my-api --python-version 3.11
cd my-api
python -m pip install -e .
```

PyPI 0.9.1, Python 3.11 및 Core Tools 4.8.0으로 확인했습니다. `main`의
미출시 변경 사항은 포함되지 않습니다. `local.settings.json`에 아래 HTTP
상태 확인 전용 설정을 저장하세요. 비밀 값과 이 파일은 커밋하지 마세요.

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "",
    "FUNCTIONS_WORKER_RUNTIME": "python"
  }
}
```

Core Tools v4가 필요합니다. 없으면 HTTP 실행을 확인할 수 없습니다.
스토리지 기반 워커에는 위 설정을 사용하지 마세요. 자세한 내용은
[영문 시작 가이드](docs/guide/getting-started.md)를 참고하세요.

```bash
func start
```

브라우저에서 `http://localhost:7071/api/health`를 여세요.

예상 응답:

```json
{"status": "ok"}
```

프로젝트 이름은 영문자 또는 숫자로 시작해야 하며 문자, 숫자,
하이픈 또는 밑줄만 사용할 수 있습니다.

## 생성 결과

생성된 구조는 트리거 바인딩, 비즈니스 로직, 공통 런타임 관심사,
테스트를 분리하여 팀이 모든 엔드포인트를 `function_app.py`에 결합하지 않고도
확장할 수 있게 합니다.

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

이 구조가 효과적인 이유:

- 트리거별 코드는 `app/functions`에 유지합니다.
- 재사용 가능한 비즈니스 규칙은 `app/services`에 유지합니다.
- 모델 계약은 `app/schemas`에 유지합니다.
- 관측성 및 런타임 헬퍼는 `app/core`에 유지합니다.
- 통합 검증은 `tests`에 유지합니다.

## 템플릿

| 템플릿 | 명령어 | 사용 사례 |
| --- | --- | --- |
| http | `afs api new my-api` | REST API, 웹훅 |
| timer | `afs worker timer my-job` | 예약 작업, 크론 |
| queue | `afs worker queue my-worker` | 메시지 처리 (Azurite) |
| blob | `afs worker blob my-blob` | 파일 처리 (Azurite) |
| servicebus | `afs worker servicebus my-bus` | 엔터프라이즈 메시징 |
| eventhub | `afs worker eventhub my-hub` | 고처리량 이벤트 스트림 수집 |
| cosmosdb | `afs advanced new --template cosmosdb my-processor` | Cosmos DB 변경 피드 처리 |
| durable | `afs advanced new --template durable my-workflow` | 오케스트레이션 워크플로우 |
| ai | `afs advanced new --template ai my-ai-api` | Azure OpenAI 채팅 완성 엔드포인트 |

참고: `afs`는 `azure-functions-scaffold`의 줄임말입니다. 둘 다 동작합니다.

템플릿 기본값:

- `http`: 상태 확인 엔드포인트와 웹훅 수신기(HMAC 서명 검증 포함).
- `timer`: NCRONTAB 표현식 설정을 사용하는 예약 트리거.
- `queue`: 로컬 Azurite 개발에 바로 사용할 수 있는 Storage Queue 트리거.
- `blob`: 파일 수집 파이프라인을 위한 Blob 트리거 스캐폴드.
- `servicebus`: 개발용 자리표시자가 포함된 Service Bus 트리거 스캐폴드.
- `eventhub`: 고처리량 이벤트 스트림을 위한 `EventHubConnection` 사용 Event Hub 트리거 스캐폴드.
- `cosmosdb`: `CosmosDBConnection`과 리스 컨테이너를 사용하는 Cosmos DB 변경 피드 프로세서.
- `durable`: HTTP 시작기, 오케스트레이터, 활동 예제가 포함된 Durable Functions 스캐폴드 (Azurite 필요).
- `ai`: `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_DEPLOYMENT` 설정이 필요한 Azure OpenAI 채팅 엔드포인트.

## 선택 기능

- `--with-openapi` - Swagger UI + OpenAPI 사양 엔드포인트
- `--with-validation` - Pydantic 요청/응답 검증
- `--with-doctor` - 상태 확인 진단
- `--azd` - `azure.yaml` 서비스 구성을 생성합니다. `infra/`의 프로비저닝 파일은 사용자가 제공합니다.
- `--with-db` - 데이터베이스 바인딩 (SQLAlchemy) *(계획 — CLI에서 아직 사용 불가)*
- `--preset minimal|standard|strict` - 도구 구성 수준

의도 중심 명령은 일반적인 기능 조합을 미리 선택합니다. 세부 플래그를 직접 제어하려면 `afs advanced new <name>`을 사용하세요.

조합 예시:

```bash
afs api new --help
afs advanced new --help
```

`--preset` 및 기능 선택 옵션은 `afs advanced new`에서만 사용합니다.

## 프로젝트 확장

기존 스캐폴딩 프로젝트에 함수를 추가합니다:

```bash
afs api add get-user --project-root ./my-api
afs advanced add timer cleanup --project-root ./my-api
afs advanced add queue sync-jobs --project-root ./my-api
afs advanced add blob ingest-reports --project-root ./my-api
afs advanced add servicebus process-events --project-root ./my-api
```

파일을 쓰기 전에 추가 내용을 미리 확인합니다:

```bash
afs advanced add servicebus process-events --project-root ./my-api --dry-run
```

일반적인 확장 흐름:

1. `afs api add <name>` 또는 `afs advanced add <trigger> <name>`으로 트리거를 추가합니다.
2. `app/services` 아래에 비즈니스 로직을 구현합니다.
3. 필요하면 `app/schemas`의 계약을 업데이트합니다.
4. `tests`에 테스트를 추가하거나 업데이트합니다.

## 배포

```bash
func azure functionapp publish <APP_NAME>
```

게시 전에:

- 프로덕션 연결에 필요한 앱 설정을 구성합니다.
- `host.json`과 함수 인증 수준을 검토합니다.
- 프로젝트 검증(`pytest`, 린트, 포맷팅)을 실행합니다.
- `func start`로 로컬 시작을 확인합니다.

## 문서

- 전체 문서: [yeongseon.dev/azure-functions-python/scaffold](https://yeongseon.dev/azure-functions-python/scaffold/)
- Python 버전 지원: [`docs/guide/configuration.md#python-version-support`](docs/guide/configuration.md#python-version-support)
- 시작하기: [`docs/guide/getting-started.md`](docs/guide/getting-started.md)
- CLI 참조: [`docs/reference/cli.md`](docs/reference/cli.md)
- 프로젝트 구조: [`docs/guide/project-structure.md`](docs/guide/project-structure.md)
- 템플릿: [`docs/guide/templates.md`](docs/guide/templates.md)
- 문제 해결: [`docs/guide/troubleshooting.md`](docs/guide/troubleshooting.md)

## 개발

정식 진입점으로 Makefile 명령을 사용하세요:

```bash
make install
make check-all
make docs
make build
```

## 에코시스템

이 패키지는 **Azure Functions Python DX Toolkit**의 일부입니다.

**설계 원칙:** `azure-functions-scaffold`는 프로젝트 생성과 템플릿 확장을 담당합니다. 런타임 라이브러리를 제공하지 않으며 — 런타임 동작은 [`azure-functions-openapi`](https://github.com/yeongseon/azure-functions-openapi-python)(API 문서화 및 스펙 생성), [`azure-functions-validation`](https://github.com/yeongseon/azure-functions-validation-python)(요청/응답 검증), [`azure-functions-langgraph`](https://github.com/yeongseon/azure-functions-langgraph-python)(LangGraph 런타임 노출)에 속합니다.

| 패키지 | 역할 |
|---------|------|
| [azure-functions-openapi-python](https://github.com/yeongseon/azure-functions-openapi-python) | OpenAPI 스펙 생성 및 Swagger UI |
| [azure-functions-validation-python](https://github.com/yeongseon/azure-functions-validation-python) | 요청/응답 검증 및 직렬화 |
| [azure-functions-db-python](https://github.com/yeongseon/azure-functions-db-python) | SQLAlchemy 기반 DB 통합 헬퍼 (폴링 기반 의사 트리거, 입력/출력/클라이언트 주입) |
| [azure-functions-langgraph-python](https://github.com/yeongseon/azure-functions-langgraph-python) | Azure Functions용 LangGraph 배포 어댑터 |
| **azure-functions-scaffold-python** | 프로젝트 스캐폴딩 CLI |
| [azure-functions-logging-python](https://github.com/yeongseon/azure-functions-logging-python) | 구조화된 로깅 및 관측성 |
| [azure-functions-doctor-python](https://github.com/yeongseon/azure-functions-doctor-python) | 배포 전 진단 CLI |
| [azure-functions-cookbook-python](https://github.com/yeongseon/azure-functions-cookbook-python) | 도그푸드 예제 — 전체 툴킷을 활용하는 실행 가능한 레시피 |

## 면책 조항

이 프로젝트는 독립적인 커뮤니티 프로젝트이며 Microsoft와 제휴되어 있지 않고,
Microsoft의 보증을 받거나 유지관리되지 않습니다.

Azure 및 Azure Functions는 Microsoft Corporation의 상표입니다.

## 라이선스

MIT
