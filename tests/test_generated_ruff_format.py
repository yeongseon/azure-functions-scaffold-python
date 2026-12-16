"""Every generated project passes the ``ruff format --check .`` its README documents (#581).

Ruff reads the generated ``pyproject.toml``, so a template that renders code Ruff would reformat
fails here before a user's first documented quality command does. Covers each registered
template, every HTTP ``--with-*`` combination that changes rendered Python, and the code that
``afs api add*`` / ``afs advanced add`` write into an existing project.
"""

from __future__ import annotations

from pathlib import Path
import subprocess
import sys

import pytest

from azure_functions_scaffold.generator import (
    ADDABLE_TRIGGERS,
    add_function,
    add_resource,
    add_route,
)
from azure_functions_scaffold.scaffolder import scaffold_project
from azure_functions_scaffold.template_registry import (
    SUPPORTED_PYTHON_VERSIONS,
    build_project_options,
    list_templates,
)

PYTHON_MINOR = f"{sys.version_info.major}.{sys.version_info.minor}"
# openapi x validation changes the rendered HTTP Python; Doctor adds no Python source.
HTTP_FEATURES = (
    (False, False),
    (True, False),
    (False, True),
    (True, True),
)


def _scaffold(
    tmp_path: Path,
    template: str,
    *,
    preset: str = "standard",
    python_version: str = PYTHON_MINOR,
    openapi: bool = False,
    validation: bool = False,
) -> Path:
    return scaffold_project(
        f"{template}-ruff-format",
        tmp_path,
        template_name=template,
        options=build_project_options(
            preset_name=preset,
            python_version=python_version,
            include_github_actions=False,
            initialize_git=False,
            include_openapi=openapi,
            include_validation=validation,
        ),
    )


def _assert_ruff_format_clean(project_root: Path) -> None:
    done = subprocess.run(
        [sys.executable, "-m", "ruff", "format", "--check", "--diff", "--no-cache", "."],
        cwd=project_root,
        capture_output=True,
        text=True,
        errors="replace",
        check=False,
    )
    assert done.returncode == 0, f"ruff format --check . failed:\n{done.stdout}\n{done.stderr}"


@pytest.mark.parametrize("template", [template.name for template in list_templates()])
def test_generated_template_passes_ruff_format(tmp_path: Path, template: str) -> None:
    _assert_ruff_format_clean(_scaffold(tmp_path, template, preset="strict"))


@pytest.mark.parametrize("python_version", SUPPORTED_PYTHON_VERSIONS)
@pytest.mark.parametrize(("openapi", "validation"), HTTP_FEATURES)
def test_generated_http_features_pass_ruff_format(
    tmp_path: Path, python_version: str, openapi: bool, validation: bool
) -> None:
    # Ruff formats for the project's target version (3.14 drops the parentheses of a
    # multi-exception ``except``), so every supported target is checked, not only this one.
    root = _scaffold(
        tmp_path, "http", python_version=python_version, openapi=openapi, validation=validation
    )
    _assert_ruff_format_clean(root)


def test_added_code_passes_ruff_format(tmp_path: Path) -> None:
    root = _scaffold(tmp_path, "http", preset="strict", openapi=True, validation=True)
    for trigger in ADDABLE_TRIGGERS:
        add_function(project_root=root, trigger=trigger, function_name=f"added-{trigger}")
    add_route(project_root=root, route_name="status")
    add_resource(project_root=root, resource_name="products")

    _assert_ruff_format_clean(root)
