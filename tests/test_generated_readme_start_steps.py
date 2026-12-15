from __future__ import annotations

from pathlib import Path
import re

import pytest

from azure_functions_scaffold.cli_common import _print_success_message
from azure_functions_scaffold.models import ProjectOptions
from azure_functions_scaffold.scaffolder import scaffold_project
from azure_functions_scaffold.template_registry import build_project_options, list_templates

_COPY_STEP = "cp local.settings.json.example local.settings.json"


def _options() -> ProjectOptions:
    return build_project_options(
        preset_name="standard",
        python_version="3.12",
        include_github_actions=False,
        initialize_git=False,
    )


@pytest.mark.parametrize("template_name", [t.name for t in list_templates()])
def test_readme_creates_local_settings_before_func_start(
    tmp_path: Path, template_name: str
) -> None:
    project = scaffold_project(
        project_name=f"{template_name}-readme-steps",
        destination=tmp_path,
        template_name=template_name,
        options=_options(),
    )
    readme = (project / "README.md").read_text(encoding="utf-8")
    blocks = [b for b in re.findall(r"```bash\n(.*?)```", readme, re.S) if "func start" in b]
    assert blocks, "README has no command block that runs func start"
    commands = [line.split("#")[0].strip() for line in blocks[0].splitlines()]

    assert _COPY_STEP in commands
    assert commands.index(_COPY_STEP) < commands.index("func start")
    assert (project / "local.settings.json.example").is_file()
    assert not (project / "local.settings.json").exists()


def test_cli_next_steps_create_local_settings_before_func_start(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _print_success_message(tmp_path / "my-api", "http", _options())

    commands = [line.split("#")[0].strip() for line in capsys.readouterr().out.splitlines()]
    assert commands.index(_COPY_STEP) < commands.index("func start")
