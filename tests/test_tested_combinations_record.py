"""The recorded tested dependency combinations must match what generated projects declare (#538)."""

from __future__ import annotations

import json
from pathlib import Path
import re

from azure_functions_scaffold.packages import AZURE_FUNCTIONS_SPECS, SUPPORTED_PACKAGES
from azure_functions_scaffold.template_registry import TEMPLATE_SPECS

_ROOT = Path(__file__).resolve().parent.parent
_RECORD = json.loads((_ROOT / "ci" / "tested-combinations.json").read_text(encoding="utf-8"))
_FLOOR = re.compile(r">=([0-9][^,]*)")


def test_record_declares_current_supported_packages() -> None:
    declared = dict(_RECORD["declared"])
    assert declared.pop("azure-functions (python<3.13)") == AZURE_FUNCTIONS_SPECS["legacy"]
    assert declared == SUPPORTED_PACKAGES


def test_record_covers_every_template_at_both_resolutions() -> None:
    seen = {(c["template"], c["resolution"]) for c in _RECORD["combinations"]}
    expected = {(t.name, r) for t in TEMPLATE_SPECS for r in ("minimum", "latest")}
    assert expected <= seen


def test_record_contains_only_passed_combinations() -> None:
    assert {c["status"] for c in _RECORD["combinations"]} == {"passed"}


def test_minimum_resolution_matches_declared_floors() -> None:
    for combo in _RECORD["combinations"]:
        if combo["resolution"] != "minimum":
            continue
        for name, version in combo["resolved"].items():
            spec = SUPPORTED_PACKAGES.get(name)
            if spec is None:
                continue
            match = _FLOOR.search(spec)
            assert match is not None
            assert version == match.group(1), f"{combo['case']}: {name}"


def test_tested_dependencies_page_lists_every_case() -> None:
    page = (_ROOT / "docs" / "reference" / "tested-dependencies.md").read_text(encoding="utf-8")
    for case in {c["case"] for c in _RECORD["combinations"]}:
        assert f"`{case}`" in page
