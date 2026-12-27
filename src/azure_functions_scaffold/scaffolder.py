from __future__ import annotations

import logging
from pathlib import Path
import re
import shutil
import subprocess  # nosec B404
import sys
import tempfile

from jinja2 import Environment, FileSystemLoader, select_autoescape
import typer

from azure_functions_scaffold.errors import ScaffoldError
from azure_functions_scaffold.filesystem import is_windows_device_name, resolve_path
from azure_functions_scaffold.generator.pyproject import _compute_requirements_txt
from azure_functions_scaffold.models import ProjectOptions, TemplateContext, TemplateSpec
from azure_functions_scaffold.packages import AZURE_FUNCTIONS_SPECS, SUPPORTED_PACKAGES
from azure_functions_scaffold.template_registry import (
    SUPPORTED_PYTHON_VERSIONS,
    build_project_options,
    get_template,
    validate_template_features,
)

logger = logging.getLogger(__name__)


def scaffold_project(
    project_name: str,
    destination: Path,
    template_name: str = "http",
    options: ProjectOptions | None = None,
    overwrite: bool = False,
    yes: bool = False,
) -> Path:
    context, target_dir, template = _resolve_scaffold_inputs(
        project_name=project_name,
        destination=destination,
        template_name=template_name,
        options=options,
    )
    logger.info(
        "Scaffolding project '%s' at %s (template=%s, preset=%s)",
        project_name,
        target_dir,
        template.name,
        context.preset_name,
    )
    if target_dir.exists():
        if not overwrite:
            raise ScaffoldError(
                f"Target directory already exists: {target_dir}. Use --overwrite to replace it."
            )
        _confirm_overwrite_or_raise(target_dir, yes=yes)
        logger.warning("Overwriting existing directory: %s", target_dir)

    template_root = template.root
    environment = Environment(
        loader=FileSystemLoader(str(template_root)),
        autoescape=select_autoescape(
            enabled_extensions=("html", "xml"),
            default_for_string=False,
            default=False,
        ),
        keep_trailing_newline=True,
    )

    target_dir.parent.mkdir(parents=True, exist_ok=True)
    temporary_dir = Path(tempfile.mkdtemp(prefix=f".{target_dir.name}-", dir=target_dir.parent))
    staging_dir = temporary_dir / target_dir.name
    staging_dir.mkdir()

    # Only shielded from the unconditional `finally` cleanup when the
    # original backup is the SOLE surviving copy of the user's project
    # (#409): a rollback that itself fails must never let `finally`
    # delete the one place the original content still exists.
    keep_temporary_dir = False
    try:
        for template_path in _iter_template_files(template_root):
            relative_path = template_path.relative_to(template_root)
            if not _should_render_template(relative_path, context):
                continue
            rendered_path = _render_path(relative_path, context)
            existing_path = target_dir / rendered_path
            if not resolve_path(existing_path).is_relative_to(target_dir):
                raise ScaffoldError(f"Generated path escapes the selected project: {rendered_path}")
            output_path = staging_dir / rendered_path
            output_path.parent.mkdir(parents=True, exist_ok=True)

            template_rel_name = relative_path.as_posix()
            if relative_path.suffix != ".j2":
                logger.debug("Copying template asset: %s -> %s", template_rel_name, output_path)
                shutil.copyfile(template_path, output_path)
                continue
            rendered_content = _render_template(environment, template_rel_name, context)
            logger.debug("Rendering template: %s -> %s", template_rel_name, output_path)
            output_path.write_text(rendered_content, encoding="utf-8")

        pyproject_path = staging_dir / "pyproject.toml"
        if pyproject_path.is_file():
            pyproject_content = pyproject_path.read_text(encoding="utf-8")
            (staging_dir / "requirements.txt").write_text(
                _compute_requirements_txt(pyproject_content),
                encoding="utf-8",
            )

        backup_dir = temporary_dir / "original"
        if target_dir.exists():
            target_dir.replace(backup_dir)
            try:
                staging_dir.replace(target_dir)
            except OSError as publish_exc:
                try:
                    backup_dir.replace(target_dir)
                except OSError as restore_exc:
                    keep_temporary_dir = True
                    msg = (
                        f"Failed to publish the scaffolded project to {target_dir} "
                        f"({publish_exc}), and restoring the original project also "
                        f"failed ({restore_exc}). The original project is preserved "
                        f"at {backup_dir} -- move it back to {target_dir} manually."
                    )
                    raise ScaffoldError(msg) from restore_exc
                raise
        else:
            staging_dir.replace(target_dir)
        if context.initialize_git:
            try:
                _initialize_git_repository(target_dir)
            except ScaffoldError:
                shutil.rmtree(target_dir)
                if backup_dir.exists():
                    try:
                        backup_dir.replace(target_dir)
                    except OSError as restore_exc:
                        keep_temporary_dir = True
                        msg = (
                            f"Git initialization failed, and restoring the original "
                            f"project to {target_dir} also failed ({restore_exc}). "
                            f"The original project is preserved at {backup_dir} -- "
                            f"move it back to {target_dir} manually."
                        )
                        raise ScaffoldError(msg) from restore_exc
                raise
    finally:
        if not keep_temporary_dir:
            shutil.rmtree(temporary_dir, ignore_errors=True)

    logger.info("Project scaffolded successfully: %s", target_dir)
    return target_dir


def describe_scaffold_project(
    project_name: str,
    destination: Path,
    template_name: str = "http",
    options: ProjectOptions | None = None,
    overwrite: bool = False,
    yes: bool = False,
) -> list[str]:
    context, target_dir, template = _resolve_scaffold_inputs(
        project_name=project_name,
        destination=destination,
        template_name=template_name,
        options=options,
    )

    lines = [
        f"Dry run: create project at {target_dir}",
        f"Template: {template.name}",
        f"Preset: {context.preset_name}",
        f"Python: {context.python_version}",
    ]
    if target_dir.exists():
        if overwrite:
            lines.append("Overwrite: enabled")
        else:
            raise ScaffoldError(
                f"Target directory already exists: {target_dir}. Use --overwrite to replace it."
            )
    if context.include_github_actions:
        lines.append("GitHub Actions: enabled")
    if context.initialize_git:
        lines.append("Git initialization: enabled")
    if context.include_openapi:
        lines.append("OpenAPI: enabled")
    if context.include_validation:
        lines.append("Validation: enabled")
    if context.include_doctor:
        lines.append("Doctor: enabled")
    if context.include_azd:
        lines.append("Azure Developer CLI (azd): enabled")

    lines.append("Files:")
    environment = Environment(
        loader=FileSystemLoader(str(template.root)),
        autoescape=select_autoescape(
            enabled_extensions=("html", "xml"),
            default_for_string=False,
            default=False,
        ),
        keep_trailing_newline=True,
    )
    pyproject_content: str | None = None
    for template_path in _iter_template_files(template.root):
        relative_path = template_path.relative_to(template.root)
        if not _should_render_template(relative_path, context):
            continue
        rendered_path = _render_path(relative_path, context)
        lines.append(f"  - {rendered_path.as_posix()}")
        if relative_path.suffix == ".j2":
            rendered_content = _render_template(environment, relative_path.as_posix(), context)
            if rendered_path.as_posix() == "pyproject.toml":
                pyproject_content = rendered_content

    if pyproject_content is not None:
        # scaffold_project() always derives requirements.txt from pyproject.toml (#368).
        _compute_requirements_txt(pyproject_content)
        lines.append("  - requirements.txt")

    return lines


def _confirm_overwrite_or_raise(target_dir: Path, *, yes: bool) -> None:
    has_git = (target_dir / ".git").is_dir()
    file_count = sum(1 for path in target_dir.rglob("*") if path.is_file())

    if has_git and not yes:
        raise ScaffoldError(
            f"Refusing to overwrite {target_dir} because it contains a .git directory. "
            f"Pass --yes if you really want to delete this repository."
        )

    if yes:
        return

    if not sys.stdin.isatty():
        raise ScaffoldError(
            f"--overwrite refused: not running in a TTY. "
            f"Pass --yes to confirm deletion of {target_dir} ({file_count} files)."
        )

    git_note = " (contains .git)" if has_git else ""
    if not typer.confirm(
        f"Delete and overwrite {target_dir}{git_note} ({file_count} files)?",
        default=False,
    ):
        raise ScaffoldError("Overwrite cancelled by user.")


def build_template_context(project_name: str, options: ProjectOptions) -> TemplateContext:
    normalized_name = validate_project_name(project_name)
    python_version = options.python_version
    return TemplateContext(
        project_name=normalized_name,
        project_slug=_slugify(normalized_name),
        python_version=python_version,
        python_upper_bound=_next_python_minor(SUPPORTED_PYTHON_VERSIONS[-1]),
        preset_name=options.preset_name,
        include_github_actions=options.include_github_actions,
        initialize_git=options.initialize_git,
        include_ruff="ruff" in options.tooling,
        include_mypy="mypy" in options.tooling,
        include_pytest="pytest" in options.tooling,
        include_openapi=options.include_openapi,
        include_validation=options.include_validation,
        include_doctor=options.include_doctor,
        include_azd=options.include_azd,
    )


def validate_project_name(project_name: str) -> str:
    normalized_name = project_name.strip()
    if not normalized_name:
        raise ScaffoldError("Project name must not be empty.")

    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9_-]*[A-Za-z0-9])?", normalized_name):
        raise ScaffoldError(
            "Project name must start and end with a letter or number and contain only "
            "letters, numbers, hyphens, or underscores."
        )
    if is_windows_device_name(normalized_name):
        raise ScaffoldError(
            f"Project name '{normalized_name}' is a reserved Windows device name. "
            "Choose a different name."
        )

    return normalized_name


def resolve_target_dir(destination: Path, project_name: str) -> Path:
    if destination.is_symlink() and not destination.exists():
        raise ScaffoldError(
            f"Destination symbolic link does not resolve to a directory: {destination}"
        )
    if destination.exists() and not destination.is_dir():
        raise ScaffoldError(f"Destination must be a directory: {destination}")
    canonical_destination = resolve_path(destination)
    target = canonical_destination / project_name
    if target.is_symlink():
        raise ScaffoldError("Project directory must not be a symbolic link.")
    return target


def _iter_template_files(template_root: Path) -> list[Path]:
    return sorted(path for path in template_root.rglob("*") if path.is_file())


def _should_render_template(relative_path: Path, context: TemplateContext) -> bool:
    if relative_path.parts[0] == ".github" and not context.include_github_actions:
        return False

    if relative_path.parts[0] == "tests" and not context.include_pytest:
        return False
    file_name = relative_path.parts[-1]
    azd_files = ("azure.yaml.j2", "main.parameters.json.j2")
    if file_name in azd_files and not context.include_azd:
        return False

    if relative_path.parts[0] == "infra" and not context.include_azd:
        return False

    return True


def _render_path(relative_path: Path, context: TemplateContext) -> Path:
    rendered_parts: list[str] = []
    for part in relative_path.parts:
        rendered = part.replace("__project_name__", context.project_slug)
        if rendered.endswith(".j2"):
            rendered = rendered[:-3]
        rendered_parts.append(rendered)
    return Path(*rendered_parts)


def _render_template(
    environment: Environment,
    template_name: str,
    context: TemplateContext,
) -> str:
    return environment.get_template(template_name).render(
        project_name=context.project_name,
        project_slug=context.project_slug,
        python_version=context.python_version,
        python_upper_bound=context.python_upper_bound,
        preset_name=context.preset_name,
        include_github_actions=context.include_github_actions,
        include_ruff=context.include_ruff,
        include_mypy=context.include_mypy,
        include_pytest=context.include_pytest,
        include_openapi=context.include_openapi,
        include_validation=context.include_validation,
        include_doctor=context.include_doctor,
        include_azd=context.include_azd,
        supported_packages=SUPPORTED_PACKAGES,
        azure_functions_specs=AZURE_FUNCTIONS_SPECS,
    )


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", value).strip("-").lower()
    return slug or "azure-functions-app"


def _next_python_minor(python_version: str) -> str:
    parts = python_version.split(".", maxsplit=1)
    msg = f"Invalid Python version format: '{python_version}'. Expected 'major.minor'."
    if len(parts) != 2:
        raise ScaffoldError(msg)
    major, minor = parts
    try:
        return f"{major}.{int(minor) + 1}"
    except ValueError as exc:
        raise ScaffoldError(msg) from exc


def _resolve_scaffold_inputs(
    *,
    project_name: str,
    destination: Path,
    template_name: str,
    options: ProjectOptions | None,
) -> tuple[TemplateContext, Path, TemplateSpec]:
    resolved_options = options or build_project_options(
        preset_name="standard",
        python_version="3.12",
        include_github_actions=False,
        initialize_git=False,
    )
    context = build_template_context(project_name, resolved_options)
    target_dir = resolve_target_dir(destination=destination, project_name=context.project_name)
    template = get_template(template_name)
    validate_template_features(template, resolved_options)
    return context, target_dir, template


def _initialize_git_repository(project_root: Path) -> None:
    logger.debug("Initializing git repository in %s", project_root)
    git_executable = shutil.which("git")
    if not git_executable:
        raise ScaffoldError("Git is not installed or not available on PATH.")

    try:
        subprocess.run(  # nosec B603
            [git_executable, "init"],
            cwd=project_root,
            check=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
    except subprocess.TimeoutExpired as exc:
        raise ScaffoldError(
            "Git initialization timed out after 30 seconds; check Git and retry."
        ) from exc
    except FileNotFoundError as exc:
        raise ScaffoldError("Git is not installed or not available on PATH.") from exc
    except subprocess.CalledProcessError as exc:
        stderr = (exc.stderr or "").strip() or "git init failed"
        raise ScaffoldError(f"Failed to initialize a git repository: {stderr}") from exc
