"""Primary CI jobs install with uv straight into the interpreter ``setup-python`` provisioned."""

from __future__ import annotations

from pathlib import Path
import re

import yaml

WORKFLOW = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "ci-test.yml"
UV_JOBS = {"quality", "test"}


def test_uv_jobs_cache_after_checkout_and_install_into_the_selected_interpreter() -> None:
    """uv hashes ``pyproject.toml`` for its cache, so checkout must come first; direct installs
    must target the interpreter ``setup-python`` provisioned, not whatever uv would discover."""
    workflow = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    uv_jobs = set()
    for name, job in workflow["jobs"].items():
        steps = job["steps"]
        uses = [step.get("uses", "").partition("@")[0] for step in steps]
        if "astral-sh/setup-uv" not in uses:
            continue
        uv_jobs.add(name)
        position = [uses.index(action) for action in ("actions/checkout", "actions/setup-python")]
        assert position == sorted(position), name
        assert position[-1] < uses.index("astral-sh/setup-uv"), name
        setup = steps[uses.index("astral-sh/setup-uv")]["with"]
        assert re.fullmatch(r"\d+\.\d+\.\d+", str(setup["version"])), name
        assert setup["require-checksums"] is True, name
        assert setup["enable-cache"] is True, name
        assert setup["cache-dependency-glob"] == "pyproject.toml", name
        installs = [step["run"] for step in steps if "uv pip install" in step.get("run", "")]
        assert installs, name
        assert all('--python "$(command -v python)"' in run for run in installs), name
    assert uv_jobs == UV_JOBS
