"""Contract tests for the supported generated HTTP option combinations (#471).

Covers requirements per enabled feature, documented routes and the Swagger spec
URL against the generated ``host.json`` prefix, and the signature-before-parse
webhook ordering when ``--with-validation`` uses direct Pydantic parsing.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
import hashlib
import hmac
import importlib
import json
import os
from pathlib import Path
import re
import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import patch

import azure.functions as func
import pytest

from azure_functions_scaffold.scaffolder import scaffold_project
from azure_functions_scaffold.template_registry import build_project_options

_SECRET = "matrix-secret"
_CONTEXT = SimpleNamespace(invocation_id="t", function_name="receive_webhook", trace_context=None)
_EVENT = {
    "event_type": "order.completed",
    "source": "shopify",
    "occurred_at": "2026-04-12T12:00:00Z",
    "data": {},
}
# (id, openapi, validation, doctor) - the supported matrix, not a Cartesian product.
MATRIX = (
    ("baseline", False, False, False),
    ("openapi", True, False, False),
    ("validation", False, True, False),
    ("all", True, True, True),
)
_PACKAGES = {
    "azure-functions-openapi": 1,
    "azure-functions-validation": 2,
    "azure-functions-doctor": 3,
}


def _generate(tmp_path: Path, openapi: bool, validation: bool, doctor: bool) -> Path:
    return scaffold_project(
        "matrix-app",
        tmp_path,
        template_name="http",
        options=build_project_options(
            preset_name="standard",
            python_version="3.12",
            include_github_actions=False,
            initialize_git=False,
            include_openapi=openapi,
            include_validation=validation,
            include_doctor=doctor,
        ),
    )


@contextmanager
def _imported(root: Path, module_name: str) -> Iterator[ModuleType]:
    sys.path.insert(0, str(root))
    try:
        importlib.invalidate_caches()
        yield importlib.import_module(module_name)
    finally:
        sys.path.remove(str(root))
        for name in list(sys.modules):
            if name in {"app", "function_app"} or name.startswith("app."):
                del sys.modules[name]


def _post(webhooks: ModuleType, body: bytes, signature: str) -> func.HttpResponse:
    request = func.HttpRequest(
        method="POST",
        url="http://localhost/api/webhooks/inbound",
        params={},
        body=body,
        route_params={},
        headers={"Content-Type": "application/json", "X-Signature": signature},
    )
    with patch.dict(os.environ, {"WEBHOOK_SECRET": _SECRET}):
        response: func.HttpResponse = webhooks.receive_webhook(request, _CONTEXT)
    return response


def _sign(body: bytes) -> str:
    return "sha256=" + hmac.new(_SECRET.encode(), body, hashlib.sha256).hexdigest()


@pytest.mark.parametrize(("combo", "openapi", "validation", "doctor"), MATRIX)
def test_requirements_match_enabled_features(
    tmp_path: Path, combo: str, openapi: bool, validation: bool, doctor: bool
) -> None:
    # Given/When: a project generated with this option combination.
    root = _generate(tmp_path, openapi, validation, doctor)
    pyproject = (root / "pyproject.toml").read_text(encoding="utf-8")
    enabled = {
        "azure-functions-openapi": openapi,
        "azure-functions-validation": validation,
        "azure-functions-doctor": doctor,
    }

    # Then: each optional package is declared exactly when its flag is on.
    for package, expected in enabled.items():
        assert (package in pyproject) is expected, f"{combo}: {package}"
    assert ("pydantic" in pyproject.lower()) is validation


@pytest.mark.parametrize(("combo", "openapi", "validation", "doctor"), MATRIX)
def test_documented_routes_are_registered_by_the_matrix(
    tmp_path: Path, combo: str, openapi: bool, validation: bool, doctor: bool
) -> None:
    # Given: a generated project for the combination.
    root = _generate(tmp_path, openapi, validation, doctor)
    source = (root / "function_app.py").read_text(encoding="utf-8")
    webhooks = (root / "app/functions/webhooks.py").read_text(encoding="utf-8")
    health = (root / "app/functions/health.py").read_text(encoding="utf-8")

    # Then: core routes always exist; docs routes exist only with --with-openapi.
    assert 'route="webhooks/inbound"' in webhooks, combo
    assert "route=" in health, combo
    assert ("register_openapi_routes(" in source) is openapi, combo
    assert 'route="openapi.json"' not in source, combo


@pytest.mark.parametrize(
    ("extensions", "prefix"),
    [
        (None, "/api"),
        ({"http": {"routePrefix": ""}}, ""),
        ({"http": {"routePrefix": "svc/v1"}}, "/svc/v1"),
    ],
)
def test_documentation_routes_follow_host_route_prefix(
    tmp_path: Path, extensions: dict[str, object] | None, prefix: str
) -> None:
    # Given: an OpenAPI project whose host.json has a default, empty or custom prefix.
    import yaml

    root = _generate(tmp_path, True, False, False)
    host = json.loads((root / "host.json").read_text(encoding="utf-8"))
    if extensions is not None:
        host["extensions"] = extensions
    (root / "host.json").write_text(json.dumps(host), encoding="utf-8")

    # When: serving the generated documentation routes.
    with _imported(root, "function_app") as module:
        handlers = {f.get_function_name(): f for f in module.app.get_functions()}
        docs = handlers["openapi_docs"]
        request = func.HttpRequest(
            method="GET", url="http://localhost/", params={}, body=b"", route_params={}
        )
        page = docs.get_user_function()(request)
        json_response = handlers["openapi_openapi_json"].get_user_function()(request)
        yaml_response = handlers["openapi_openapi_yaml"].get_user_function()(request)
        bindings = {
            name: next(b for b in fn.get_bindings() if b.type == "httpTrigger")
            for name, fn in handlers.items()
        }

    # Then: Swagger points at the prefixed spec, JSON/YAML agree with the bindings
    # and with each other, YAML keeps its media type and docs stay anonymous.
    assert f'"{prefix}/openapi.json"' in page.get_body().decode()
    expected = {f"{prefix}/health": ["get"], f"{prefix}/webhooks/inbound": ["post"]}
    json_paths = json.loads(json_response.get_body())["paths"]
    yaml_paths = yaml.safe_load(yaml_response.get_body())["paths"]
    assert {p: sorted(o) for p, o in json_paths.items()} == expected
    assert {p: sorted(o) for p, o in yaml_paths.items()} == expected
    assert yaml_response.mimetype == "application/yaml"
    docs_bindings = [b for n, b in bindings.items() if n.startswith("openapi_")]
    assert len(docs_bindings) == 3
    assert all(b.auth_level == func.AuthLevel.ANONYMOUS for b in docs_bindings)
    assert bindings["receive_webhook"].auth_level == func.AuthLevel.FUNCTION
    assert bindings["openapi_docs"].route == "docs"


def test_validation_webhook_verifies_signature_before_parsing_and_avoids_validate_http(
    tmp_path: Path,
) -> None:
    # Given: a validation-enabled project.
    root = _generate(tmp_path, False, True, False)
    source = (root / "app/functions/webhooks.py").read_text(encoding="utf-8")
    assert "validate_http" not in source
    assert source.index("verify_signature(") < source.index("req.get_json()")

    with _imported(root, "app.functions.webhooks") as webhooks:
        bad = b"{not json"
        good = json.dumps(_EVENT).encode()
        wrong_shape = json.dumps({"event_type": "x"}).encode()

        # When/Then: an invalid signature wins over an invalid body (401, not 400/422).
        assert _post(webhooks, bad, "sha256=" + "0" * 64).status_code == 401
        assert _post(webhooks, wrong_shape, "sha256=" + "0" * 64).status_code == 401
        # Signed but malformed JSON -> 400; signed but wrong schema -> 422; valid -> 202.
        assert _post(webhooks, bad, _sign(bad)).status_code == 400
        assert _post(webhooks, wrong_shape, _sign(wrong_shape)).status_code == 422
        assert _post(webhooks, good, _sign(good)).status_code == 202


def test_openapi_with_validation_documents_runtime_status_codes(tmp_path: Path) -> None:
    # Given: openapi + validation project.
    root = _generate(tmp_path, True, True, False)
    source = (root / "app/functions/webhooks.py").read_text(encoding="utf-8")

    # Then: the documented responses match the direct-Pydantic runtime behavior.
    for status in ("202", "400", "401", "422"):
        assert re.search(rf"\b{status}:", source), status
    assert "validate_http" not in source


@pytest.mark.parametrize("validation", [False, True])
def test_openapi_spec_paths_match_registered_bindings(tmp_path: Path, validation: bool) -> None:
    # Given: an openapi project whose functions carry documented routes.
    from azure_functions_openapi.spec import get_openapi_json, get_openapi_yaml
    import yaml

    root = _generate(tmp_path, True, validation, False)

    # When: generating JSON and YAML after the full app is registered.
    with _imported(root, "app.functions.webhooks"), _imported(root, "app.functions.health"):
        spec = json.loads(get_openapi_json(title="t", version="1"))
        yaml_spec = yaml.safe_load(get_openapi_yaml(title="t", version="1"))

    # Then: the paths and methods come from the bindings, with no fallback path.
    expected = {"/api/health": ["get"], "/api/webhooks/inbound": ["post"]}
    assert {path: sorted(ops) for path, ops in spec["paths"].items()} == expected
    assert {path: sorted(ops) for path, ops in yaml_spec["paths"].items()} == expected
    assert "/api/receive_webhook" not in spec["paths"]
