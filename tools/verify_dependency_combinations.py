"""Verify generated starters against minimum and latest published dependencies (#538).

For each case the script generates a project from this checkout, installs it into a fresh
Python 3.11 virtualenv, imports the ``FunctionApp`` entrypoint and (for OpenAPI variants)
generates the spec. It records only combinations that actually passed.

- ``minimum``: ``uv pip install --resolution lowest-direct`` -- every dependency the generated
  ``pyproject.toml`` declares directly resolves to its declared floor (transitive packages
  resolve to the newest compatible release).
- ``latest``: the newest releases allowed by the declared specifiers.

Usage::

    python tools/verify_dependency_combinations.py            # verify and rewrite the record
    python tools/verify_dependency_combinations.py --check    # verify, fail if record drifts

``--check`` ignores the Python patch release and the versions the ``latest`` rows resolved to,
which change whenever upstream publishes; rerun without ``--check`` to refresh those.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import UTC, datetime
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import Any, cast

from azure_functions_scaffold import __version__
from azure_functions_scaffold.packages import AZURE_FUNCTIONS_SPECS, SUPPORTED_PACKAGES
from azure_functions_scaffold.scaffolder import scaffold_project
from azure_functions_scaffold.template_registry import build_project_options

REPO_ROOT = Path(__file__).resolve().parent.parent
RECORD_PATH = REPO_ROOT / "ci" / "tested-combinations.json"
DOCS_PATH = REPO_ROOT / "docs" / "reference" / "tested-dependencies.md"
PYTHON_VERSION = "3.11"
RESOLUTIONS = {"minimum": ["--resolution", "lowest-direct"], "latest": []}
REPORTED = (
    "azure-functions",
    "azure-functions-logging",
    "azure-functions-openapi",
    "azure-functions-validation",
    "azure-functions-doctor",
    "azure-functions-durable",
    "azure-functions-langgraph",
    "langgraph",
    "openai",
    "pydantic",
)

_PROBE = """
import importlib, json, sys
sys.path.insert(0, ".")
module = importlib.import_module("function_app")
app = getattr(module, "app", None) or getattr(module, "func_app")
import azure.functions as func
assert isinstance(app, func.FunctionApp), type(app)
functions = sorted(f.get_function_name() for f in app.get_functions())
assert functions, "no functions registered"
paths = None
if {openapi}:
    from azure_functions_openapi import get_openapi_json
    paths = sorted(json.loads(get_openapi_json(title="t", version="1"))["paths"])
    assert paths, "empty OpenAPI spec"
print(json.dumps({{"functions": functions, "openapi_paths": paths}}))
"""


@dataclass(frozen=True)
class Case:
    name: str
    template: str
    openapi: bool = False
    validation: bool = False
    doctor: bool = False


CASES = (
    Case("http", "http"),
    Case("http+openapi", "http", openapi=True),
    Case("http+validation", "http", validation=True),
    Case("http+openapi+validation", "http", openapi=True, validation=True),
    # The features `afs api new` enables by default.
    Case("http+openapi+validation+doctor", "http", openapi=True, validation=True, doctor=True),
    Case("langgraph", "langgraph"),
    Case("ai", "ai"),
    Case("durable", "durable"),
    Case("timer", "timer"),
    Case("queue", "queue"),
    Case("blob", "blob"),
    Case("servicebus", "servicebus"),
    Case("eventhub", "eventhub"),
    Case("cosmosdb", "cosmosdb"),
)


def _run(cmd: list[str], cwd: Path) -> str:
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)}\n{result.stdout}\n{result.stderr}")
    return result.stdout


def _verify(case: Case, resolution: str, workdir: Path) -> dict[str, object]:
    options = build_project_options(
        preset_name="standard",
        python_version=PYTHON_VERSION,
        include_github_actions=False,
        initialize_git=False,
        include_openapi=case.openapi,
        include_validation=case.validation,
        include_doctor=case.doctor,
    )
    root = workdir / resolution
    root.mkdir()
    project = scaffold_project("combo", root, template_name=case.template, options=options)
    venv = project / ".venv"
    _run(["uv", "venv", "-q", "--python", PYTHON_VERSION, str(venv)], project)
    python = venv / "bin" / "python"
    _run(
        ["uv", "pip", "install", "-q", "--python", str(python), *RESOLUTIONS[resolution], "."],
        project,
    )
    probe = _run([str(python), "-c", _PROBE.format(openapi=case.openapi)], project)
    listing = json.loads(
        _run(["uv", "pip", "list", "--python", str(python), "--format", "json"], project)
    )
    installed = {p["name"].lower(): p["version"] for p in listing}
    interpreter = _run(
        [str(python), "-c", "import platform;print(platform.python_version())"], project
    )
    return {
        "python": interpreter.strip(),
        "resolved": {name: installed[name] for name in REPORTED if name in installed},
        "probe": json.loads(probe),
    }


def build_record() -> dict[str, object]:
    combinations: list[dict[str, object]] = []
    with tempfile.TemporaryDirectory(prefix="afs-combos-") as tmp:
        for case in CASES:
            for resolution in RESOLUTIONS:
                workdir = Path(tmp) / f"{case.name}-{resolution}"
                workdir.mkdir()
                outcome = _verify(case, resolution, workdir)
                combinations.append(
                    {
                        "case": case.name,
                        "template": case.template,
                        "openapi": case.openapi,
                        "validation": case.validation,
                        "doctor": case.doctor,
                        "resolution": resolution,
                        **outcome,
                        "status": "passed",
                    }
                )
                print(f"passed: {case.name} [{resolution}]", flush=True)
    return {
        "schema": 1,
        "scaffold_version": __version__,
        "verified_on": datetime.now(UTC).date().isoformat(),
        "python_minor": PYTHON_VERSION,
        "declared": {
            **SUPPORTED_PACKAGES,
            "azure-functions (python<3.13)": AZURE_FUNCTIONS_SPECS["legacy"],
        },
        "resolution_modes": {
            "minimum": (
                "uv pip install --resolution lowest-direct (declared floors of direct dependencies)"
            ),
            "latest": "uv pip install (newest releases allowed by the declared specifiers)",
        },
        "combinations": combinations,
    }


def render_docs(record: dict[str, object]) -> str:
    combos = cast("list[dict[str, Any]]", record["combinations"])
    lines = [
        "# Tested dependency combinations",
        "",
        "<!-- Generated by tools/verify_dependency_combinations.py from "
        "ci/tested-combinations.json. Do not edit by hand. -->",
        "",
        "Generated projects declare dependency floors (and, for `azure-functions`, an upper "
        "bound), not exact pins. Companion libraries release breaking changes before 1.0, so "
        "this page lists the combinations that were **actually installed and run**, not a "
        "compatibility guarantee for every version in between.",
        "",
        f"Verified with scaffold `{record['scaffold_version']}` on "
        f"{record['verified_on']}, in fresh Python {record['python_minor']} virtual "
        "environments. Each combination was generated from the template, installed, imported "
        "(`FunctionApp` registered its functions) and, for OpenAPI variants, produced a "
        "non-empty OpenAPI spec. Only the combinations below are verified; the full matrix "
        "of optional features and Python versions is not.",
        "",
        "- **minimum**: `uv pip install --resolution lowest-direct`, so every directly "
        "declared dependency resolves to its floor; transitive packages resolve to the newest "
        "compatible release.",
        "- **latest**: the newest releases allowed by the declared specifiers.",
        "",
        "Generated projects you have already edited are independent of future scaffold "
        "releases; this record only describes what a freshly generated project resolves to.",
        "",
        "| Starter | Resolution | Python | Resolved direct dependencies |",
        "| --- | --- | --- | --- |",
    ]
    for combo in combos:
        resolved = cast("dict[str, str]", combo["resolved"])
        versions = ", ".join(f"`{n}` {v}" for n, v in resolved.items())
        lines.append(
            f"| `{combo['case']}` | {combo['resolution']} | {combo['python']} | {versions} |"
        )
    lines += [
        "",
        "## Updating the record",
        "",
        "Changing a floor in `src/azure_functions_scaffold/packages.py` (and the matching "
        "`ci/constraints-min.txt` pin) should be done together with:",
        "",
        "```bash",
        "python tools/verify_dependency_combinations.py   # needs uv and Python 3.11",
        "git diff ci/tested-combinations.json docs/reference/tested-dependencies.md",
        "```",
        "",
        "The diff shows exactly which resolved versions changed. Bounds should only change "
        "after every case passes. `tests/test_tested_combinations_record.py` fails when the "
        "recorded declared specifiers drift from `SUPPORTED_PACKAGES`.",
        "",
    ]
    return "\n".join(lines)


def comparable(record: dict[str, Any]) -> dict[str, Any]:
    """Drop what moves without a change to this repository, for ``--check``.

    The Python patch release depends on the machine, and the ``latest`` rows resolve to whatever
    upstream published last. The declared specifiers, the case coverage, the probe results and
    the ``minimum`` rows (pinned by the declared floors) stay in the comparison.
    """
    result = json.loads(json.dumps(record))
    result.pop("verified_on", None)
    for combo in result["combinations"]:
        combo["python"] = ".".join(combo["python"].split(".")[:2])
        if combo["resolution"] == "latest":
            combo.pop("resolved", None)
    return cast("dict[str, Any]", result)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="fail when the declared floors, coverage or probe results no longer match the record",
    )
    args = parser.parse_args()
    record = build_record()
    text = json.dumps(record, indent=2, sort_keys=False) + "\n"
    if args.check:
        current = json.loads(RECORD_PATH.read_text(encoding="utf-8"))
        if comparable(current) != comparable(json.loads(text)):
            print("ci/tested-combinations.json is stale; rerun without --check and review the diff")
            return 1
        return 0
    RECORD_PATH.write_text(text, encoding="utf-8")
    DOCS_PATH.write_text(render_docs(record), encoding="utf-8")
    print(f"wrote {RECORD_PATH.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
