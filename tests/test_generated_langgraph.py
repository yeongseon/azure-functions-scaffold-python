from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess
import sys

from azure_functions_scaffold.scaffolder import scaffold_project
from azure_functions_scaffold.template_registry import build_project_options


def test_langgraph_project_installs_and_imports_function_app(tmp_path: Path) -> None:
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}"
    project_root = scaffold_project(
        "langgraph-runtime",
        tmp_path,
        template_name="langgraph",
        options=build_project_options(
            preset_name="strict",
            python_version=python_version,
            include_github_actions=False,
            initialize_git=False,
        ),
    )

    subprocess.run(
        ["uv", "sync", "--python", python_version, "--all-extras"],
        cwd=project_root,
        capture_output=True,
        text=True,
        check=True,
    )
    result = subprocess.run(
        [str(project_root / ".venv" / "bin" / "python"), "-c", "import function_app"],
        cwd=project_root,
        capture_output=True,
        text=True,
        check=False,
    )
    routes_result = subprocess.run(
        [
            str(project_root / ".venv" / "bin" / "python"),
            "-c",
            "import json, function_app; print(json.dumps(sorted("
            "f'{m.name} /api/{b.route}' for fn in function_app.func_app.get_functions() "
            "for b in fn.get_bindings() if getattr(b, 'route', None) is not None "
            "for m in b.methods)))",
        ],
        cwd=project_root,
        capture_output=True,
        text=True,
        check=False,
    )
    typecheck = subprocess.run(
        [str(project_root / ".venv" / "bin" / "python"), "-m", "mypy", "."],
        cwd=project_root,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert typecheck.returncode == 0, typecheck.stdout + typecheck.stderr
    assert routes_result.returncode == 0, routes_result.stderr
    registered = json.loads(routes_result.stdout)
    readme = (project_root / "README.md").read_text(encoding="utf-8")
    documented = sorted(
        f"{method} {path}"
        for method, path in re.findall(r"`(GET|POST) http://localhost:7071(/api/[^`]+)`", readme)
    )
    assert documented
    assert documented == registered
