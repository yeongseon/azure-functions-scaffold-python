# Azure Functions Scaffold

다른 언어: [English](README.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md)

> ℹ️ 이 번역은 커뮤니티가 관리하는 참고용 문서로, 최신 [English README](README.md)보다 뒤처질 수 있습니다. 정확한 최신 정보는 영어 원문을 기준으로 하세요.

계층형 Azure Functions Python v2 스타터를 생성한 뒤, 코드를 직접 소유하고 수정합니다.
단순한 함수 하나 대신 미리 구성된 로깅, API 통합, 테스트가 필요하면 scaffold를 선택하세요.
CLI는 코드를 생성할 뿐이며 앱을 호스팅하거나 프로덕션 수준으로 보호하지 않습니다.
가장 작은 공식 골격이 필요하면 Microsoft의 Core Tools를 사용하세요.

## 설치

Python 3.11–3.14를 사용하세요. 아래 예시는 3.11 기준입니다.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install azure-functions-scaffold
```

Windows PowerShell에서는 `.venv\Scripts\Activate.ps1`로 활성화하세요.
소스 체크아웃이 아니라 게시된 최신 **PyPI 0.10.0**로 확인했습니다.
저장소 `main`에는 미출시 변경이 포함되어 있으니 설치된 출력을 직접 확인하세요.
Python 3.10에서는 이전 버전의 패키지가 설치되므로 지원되는 인터프리터를 사용하세요.

## 빠른 시작

HTTP API를 생성하고 테스트를 실행합니다. Azure 계정은 필요 없습니다:

```bash
afs api new my-api --python-version 3.11
cd my-api
python -m pip install -e '.[dev]'
python -m pytest -q
```

생성 요약: `http`, `strict`, Python `3.11`, `openapi, validation, doctor`.
수정하지 않은 게시 스타터의 테스트 결과는 **15 passed**입니다.
생성 명령은 의존성을 설치하거나 호스트를 시작하지 않습니다.
프로젝트 이름은 영숫자로 시작하고 문자, 숫자, 하이픈, 밑줄만 포함해야 합니다.
`afs api new --help`로 옵션을 확인하세요. 프리셋과 기능 플래그는 `afs api new`가 아니라 `afs advanced new --help`에서 확인합니다.
[명령과 옵션 참조](docs/reference/cli.md#command-overview)를 참고하세요.

실제 HTTP 요청을 보내려면 [Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)를 설치하세요.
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

위 설정은 **HTTP 상태 확인 전용**이며 워커에 사용하면 안 됩니다.
생성된 예시는 대신 Azurite를 선택하므로, `UseDevelopmentStorage=true`를 유지한다면 Azurite를 먼저 실행하세요.
상태 확인에는 웹훅 비밀 값이나 Azure 자격 증명이 필요하지 않습니다.
환경을 활성화한 상태에서 `my-api/`에서 호스트를 시작합니다:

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

Python 3.11.15와 Core Tools 4.8.0으로, 포트 충돌을 피해 포트 7097에서 재확인했습니다.
Core Tools가 없으면 테스트와 import는 통과해도 HTTP 실행은 검증되지 않은 상태로 남습니다.
로컬 요청은 기본적으로 함수 키를 강제하지 않습니다.
전체 절차, API URL, 검증 범위는 [시작 가이드](docs/guide/getting-started.md)에서 관리합니다.

## 왜 `func init` 대신 `afs new`를 사용해야 할까?

- 가장 작은 Microsoft 관리 골격이 필요하거나 공식 Azure Functions 튜토리얼을 그대로 따르려면 **`func init`** 을 선택하세요.
- 계층형 코드, 구조화된 로깅, 샘플 테스트, 미리 선택된 OpenAPI·validation·Doctor 통합이 필요하면 **scaffold** 를 선택하세요.
  GitHub Actions는 `--github-actions`로 선택합니다.

`afs new`는 `afs api new`의 단축 명령이며 Core Tools를 대체하지 않습니다.
의존성과 도구를 줄이려면 [HTTP 스타터와 프리셋](docs/guide/templates.md#choosing-an-http-starter)을 비교해 보세요.
생성된 프로젝트는 이 CLI에 대한 런타임 의존성이 없습니다.

## 왜 사용해야 할까

`host.json`, `function_app.py`, 애플리케이션 디렉터리, 도구 설정에 드는 시간을 줄입니다.
배포 전에 생성된 코드를 검토하고 프로젝트에 맞게 수정하세요.

## 범위

Azure Functions Python **v2 프로그래밍 모델**의 프로젝트 생성과 확장. [Python 버전 지원](docs/guide/configuration.md#python-version-support).

## 이 패키지가 하지 않는 것

인프라 프로비저닝, ID 구성, 프로덕션 수준의 권한 부여, 런타임 통합 구현은 하지 않습니다. [보안 가이드](docs/guide/security.md)를 참고하세요.

## 기능

통합과 도구 선택은 [Features & Presets](docs/guide/features.md)에서, 명령은 [CLI 참조](docs/reference/cli.md)에서 확인하세요.
`afs`는 `azure-functions-scaffold`의 짧은 별칭입니다.

## 생성 결과

HTTP 스타터는 `app/functions/`, `app/services/`, `app/schemas/`, `app/core/`를 분리하며
`function_app.py`, 설정 예시, 의존성과 테스트를 포함합니다. [검증된 전체 구조](docs/guide/project-structure.md#tree-view).

## 템플릿

[Templates 가이드](docs/guide/templates.md)가 `http`, `timer`, `queue`, `blob`, `servicebus`, `eventhub`, `cosmosdb`, `durable`,
`ai`, `langgraph`의 명령과 서비스 요구 사항을 담은 공식 목록입니다.
게시된 HTTP와 timer 테스트/import 결과는 [시작 가이드](docs/guide/getting-started.md#validate-without-a-local-host)를 참고하세요.
이 결과는 스토리지 리스너나 클라우드 실행을 보증하지 않습니다.
게시 버전과 `main`의 인증 기본값은 다를 수 있습니다. [생성 앱 보안](docs/guide/security.md).

## 선택 기능

[Features & Presets](docs/guide/features.md)를 참고하세요. `--azd`는 `azure.yaml` 서비스 구성을 생성하며
`infra/`의 프로비저닝 파일은 사용자가 제공합니다.

## 프로젝트 확장

### 라우트 추가

가벼운 라우트 생성은 [CLI 참조](docs/reference/cli.md#api-add-route)를 참고하세요.

### 리소스 추가

CRUD 리소스 생성은 [CLI 참조](docs/reference/cli.md#api-add-resource)를 참고하세요.

### 함수 추가

Blueprint와 테스트 추가는 [프로젝트 확장](docs/guide/expanding.md)을 참고하세요.

### 비 HTTP 트리거 추가

[확장 절차와 드라이 런](docs/guide/expanding.md)을 참고하세요.
CLI를 업그레이드해도 기존 프로젝트는 갱신되지 않습니다. 앱을 덮어쓰지 말고
새 디렉터리에 최신 출력을 생성해 차이를 검토하세요. [업그레이드 또는 재생성](docs/guide/security.md).

## 배포

로컬 검증 후 [Azure 배포](docs/deployment.md)를 따르세요.
`local.settings.json`을 커밋하거나 개발용 비밀 값을 배포 구성에 복사하지 마세요.
Azure 배포와 클라우드 인증은 여기서 검증하지 않았습니다.

## 문서

- [전체 문서](https://yeongseon.dev/azure-functions-python/scaffold/)
- [시작 가이드](docs/guide/getting-started.md)
- [CLI 참조](docs/reference/cli.md)
- [프로젝트 구조](docs/guide/project-structure.md)
- [템플릿](docs/guide/templates.md)
- [문제 해결](docs/guide/troubleshooting.md)

## 개발

소스 체크아웃 설정과 저장소 점검은 [Contributing](CONTRIBUTING.md#local-development-quickstart)을 참고하세요.
이는 게시된 CLI 설치 및 생성 앱 테스트와는 별개입니다.
`make install`, `make doctor`(읽기 전용), `make check-all`, `make docs`, `make build`를 사용하세요.
자체 인터프리터를 쓰는 작업에서는 `make install-ci PYTHON=python3.12`가 Hatch 환경을 만드는 대신
해당 인터프리터에 `dev`와 `docs` extras를 설치합니다.

## 에코시스템

Azure Functions Python DX Toolkit의 일부입니다. Scaffold는 런타임 동작이 아니라 생성을 담당합니다.
Cookbook은 실행 가능한 dogfood 예제를 제공합니다.

| 패키지 | 역할 |
|--------|------|
| [azure-functions-openapi-python](https://github.com/yeongseon/azure-functions-openapi-python) | OpenAPI 스펙 생성과 Swagger UI |
| [azure-functions-validation-python](https://github.com/yeongseon/azure-functions-validation-python) | 요청/응답 검증과 직렬화 |
| [azure-functions-db-python](https://github.com/yeongseon/azure-functions-db-python) | SQLAlchemy 기반 DB 도우미: 폴링 방식 의사 트리거와 입력/출력/클라이언트 주입 |
| [azure-functions-langgraph-python](https://github.com/yeongseon/azure-functions-langgraph-python) | Azure Functions용 LangGraph 배포 어댑터 |
| **azure-functions-scaffold-python** | 프로젝트 스캐폴딩 CLI |
| [azure-functions-logging-python](https://github.com/yeongseon/azure-functions-logging-python) | 구조화된 로깅과 관측성 |
| [azure-functions-doctor-python](https://github.com/yeongseon/azure-functions-doctor-python) | 배포 전 진단 CLI |
| [azure-functions-cookbook-python](https://github.com/yeongseon/azure-functions-cookbook-python) | 툴킷을 활용한 실행 가능한 레시피 |

## AI 코딩 어시스턴트용

간결한 CLI 컨텍스트는 [llms.txt](llms.txt), 전체 명령, 옵션, 워크플로 참조는 [llms-full.txt](llms-full.txt)를 참고하세요.
버전별 옵션은 설치된 CLI의 도움말을 확인하세요.

## 기여

설정과 기여 절차는 [Contributing](CONTRIBUTING.md)을 참고하세요.
처음 오신 분도 환영합니다. [good first issue](https://github.com/yeongseon/azure-functions-scaffold-python/labels/good%20first%20issue)와
[help wanted](https://github.com/yeongseon/azure-functions-scaffold-python/labels/help%20wanted)를 살펴보거나,
목록이 비어 있어도 작은 문서 개선을 제안해 주세요.

## 면책 조항

이 독립 커뮤니티 프로젝트는 Microsoft와 제휴하거나 Microsoft의 보증 또는 유지관리를 받지 않습니다.
Azure 및 Azure Functions는 Microsoft의 상표입니다.

## 라이선스

[MIT](LICENSE)
