import os
import tempfile
from pathlib import Path


PLAN_TEXT_MAX_CHARS = 200000
PLAN_TEXT_MAX_LINES = 250


def read_plan_from_repo(repo_path: str, plan_path: str) -> str:
    path = resolve_plan_path(repo_path, plan_path, must_exist=True)
    return _read_plan_file(path, plan_path)


def write_plan_to_repo(repo_path: str, plan_path: str, plan_text: str) -> str:
    # Validate non-blank content while preserving the exact text written.
    require_value(plan_text, "plan_text")
    _validate_plan_size(plan_text, "plan_text")
    _validate_plan_line_count(plan_text, "plan_text")

    path = resolve_plan_path(repo_path, plan_path, must_exist=False)
    path.parent.mkdir(parents=True, exist_ok=True)
    _atomic_write_text(path, plan_text)

    return path.relative_to(Path(repo_path).resolve()).as_posix()


def resolve_plan_path(
    repo_path: str,
    plan_path: str,
    must_exist: bool,
) -> Path:
    plan_path = require_value(plan_path, "plan_path")
    repo_root = Path(repo_path).resolve()
    candidate = Path(plan_path).expanduser()

    if not candidate.is_absolute():
        candidate = repo_root / candidate

    resolved = candidate.resolve()

    try:
        resolved.relative_to(repo_root)
    except ValueError as exc:
        raise ValueError("Plan path must be inside the repository.") from exc

    if must_exist:
        if not resolved.exists():
            raise ValueError(f"Plan path '{plan_path}' does not exist.")

        if not resolved.is_file():
            raise ValueError(f"Plan path '{plan_path}' is not a file.")

    elif resolved.exists() and not resolved.is_file():
        raise ValueError(f"Plan path '{plan_path}' is not a file.")

    return resolved


def require_value(value: str | None, field_name: str) -> str:
    if value is None:
        raise ValueError(f"{field_name} is required.")

    stripped_value = value.strip()

    if not stripped_value:
        raise ValueError(f"{field_name} is required.")

    return stripped_value


def _read_plan_file(path: Path, plan_path: str) -> str:
    if path.stat().st_size > PLAN_TEXT_MAX_CHARS * 4:
        raise ValueError(f"Plan path '{plan_path}' exceeds the plan size limit.")

    with path.open("r", encoding="utf-8", newline="") as plan_file:
        plan_text = plan_file.read()

    if not plan_text.strip():
        raise ValueError(f"Plan path '{plan_path}' is empty.")

    _validate_plan_size(plan_text, f"Plan path '{plan_path}'")

    return plan_text


def _validate_plan_size(plan_text: str, label: str) -> None:
    if len(plan_text) > PLAN_TEXT_MAX_CHARS:
        raise ValueError(f"{label} exceeds the plan size limit.")


def _validate_plan_line_count(plan_text: str, label: str) -> None:
    if len(plan_text.splitlines()) > PLAN_TEXT_MAX_LINES:
        raise ValueError(f"{label} exceeds the 250-line plan limit.")


def _atomic_write_text(path: Path, text: str) -> None:
    temp_path: str | None = None

    try:
        with tempfile.NamedTemporaryFile(
            "w",
            dir=path.parent,
            encoding="utf-8",
            delete=False,
            prefix=f".{path.name}.",
            suffix=".tmp",
        ) as temp_file:
            temp_path = temp_file.name
            temp_file.write(text)

        os.replace(temp_path, path)
    finally:
        if temp_path is not None and Path(temp_path).exists():
            Path(temp_path).unlink()
