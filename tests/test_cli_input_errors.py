"""Input and filesystem errors must produce a message, not a traceback or a silent rename."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from azure_functions_scaffold.cli import app
from azure_functions_scaffold.errors import ScaffoldError
from azure_functions_scaffold.generator import add_function
from azure_functions_scaffold.scaffolder import scaffold_project, validate_project_name


@pytest.mark.parametrize("name", ["CON", "nul", "Com1", "lpt9"])
def test_project_name_rejects_windows_device_names(name: str) -> None:
    with pytest.raises(ScaffoldError, match="reserved Windows device name"):
        validate_project_name(name)


@pytest.mark.parametrize("name", ["console", "com10", "auxiliary"])
def test_project_name_allows_names_that_only_resemble_devices(name: str) -> None:
    assert validate_project_name(name) == name


@pytest.mark.parametrize(
    ("name", "message"),
    [
        ("../x", "path separators"),
        ("a\\b", "path separators"),
        ("con", "reserved Windows device name"),
    ],
)
def test_add_function_rejects_unusable_names(tmp_path: Path, name: str, message: str) -> None:
    project = scaffold_project("project", tmp_path)

    with pytest.raises(ScaffoldError, match=message):
        add_function(project_root=project, trigger="http", function_name=name)


def test_new_reports_write_failure_without_traceback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def deny(*args: object, **kwargs: object) -> str:
        raise PermissionError("Permission denied")

    monkeypatch.setattr("tempfile.mkdtemp", deny)

    result = CliRunner().invoke(app, ["api", "new", "project", "--destination", str(tmp_path)])

    assert result.exit_code == 1
    assert "Cannot write the project: Permission denied" in result.output


def test_add_reports_write_failure_without_traceback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = scaffold_project("project", tmp_path)

    def deny(**kwargs: object) -> Path:
        raise PermissionError("Permission denied")

    monkeypatch.setattr("azure_functions_scaffold.cli_common.add_function", deny)

    result = CliRunner().invoke(app, ["api", "add", "hello", "--project-root", str(project)])

    assert result.exit_code == 1
    assert "Permission denied" in result.output
