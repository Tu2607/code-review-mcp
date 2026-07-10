import os
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path


PLAN_TEXT_MAX_CHARS = 200000


@dataclass(frozen=True)
class PlanChange:
    old: str
    new: str


def read_plan_from_repo(repo_path: str, plan_path: str) -> str:
    path = resolve_plan_path(repo_path, plan_path, must_exist=True)
    return _read_plan_file(path, plan_path)


def write_plan_to_repo(repo_path: str, plan_path: str, plan_text: str) -> str:
    # Validate non-blank content while preserving the exact text written.
    require_value(plan_text, "plan_text")
    _validate_plan_size(plan_text, "plan_text")

    path = resolve_plan_path(repo_path, plan_path, must_exist=False)
    path.parent.mkdir(parents=True, exist_ok=True)
    _atomic_write_text(path, plan_text)

    return path.relative_to(Path(repo_path).resolve()).as_posix()


def apply_plan_revision(
    repo_path: str,
    plan_path: str,
    revision_text: str,
) -> tuple[str, list[PlanChange]]:
    raw_plan = read_plan_from_repo(repo_path, plan_path)
    newline = _detect_newline(raw_plan)
    current_plan = _normalize_newlines(raw_plan)
    changes = parse_plan_changes(revision_text)
    replacements: list[tuple[int, int, str]] = []

    for change in changes:
        occurrence_count = current_plan.count(change.old)

        if occurrence_count == 0:
            raise ValueError("A proposed old section was not found in the plan.")

        if occurrence_count > 1:
            raise ValueError("A proposed old section matched multiple plan sections.")

        start = current_plan.index(change.old)
        replacements.append((start, start + len(change.old), change.new))

    replacements.sort(key=lambda replacement: replacement[0])

    for index, replacement in enumerate(replacements[1:], start=1):
        previous_replacement = replacements[index - 1]

        if replacement[0] < previous_replacement[1]:
            raise ValueError("Proposed old sections overlap in the plan.")

    revised_plan_parts: list[str] = []
    cursor = 0

    for start, end, replacement_text in replacements:
        revised_plan_parts.append(current_plan[cursor:start])
        revised_plan_parts.append(replacement_text)
        cursor = end

    revised_plan_parts.append(current_plan[cursor:])
    revised_plan = "".join(revised_plan_parts)
    plan_to_write = _restore_newlines(revised_plan, newline)

    _validate_plan_size(plan_to_write, "revised plan")
    write_plan_to_repo(repo_path, plan_path, plan_to_write)

    return plan_to_write, changes


def parse_plan_changes(revision_text: str) -> list[PlanChange]:
    require_value(revision_text, "revision_text")
    revision_text = _normalize_newlines(revision_text)
    changes: list[PlanChange] = []
    cursor = 0

    while True:
        old_header = re.search(r"Old:[ \t]*\n<<<OLD\n", revision_text[cursor:])

        if old_header is None:
            break

        old_start = cursor + old_header.end()
        old_end = revision_text.find("\nOLD>>>", old_start)

        if old_end == -1:
            raise ValueError("Malformed Old/New pair: missing OLD>>> marker.")

        new_header_start = old_end + len("\nOLD>>>")
        new_header = re.match(
            r"[ \t\n]*New:[ \t]*\n<<<NEW\n",
            revision_text[new_header_start:],
        )

        if new_header is None:
            raise ValueError("Malformed Old/New pair: missing New block.")

        new_start = new_header_start + new_header.end()
        new_end = revision_text.find("\nNEW>>>", new_start)

        if new_end == -1:
            raise ValueError("Malformed Old/New pair: missing NEW>>> marker.")

        changes.append(
            PlanChange(
                old=revision_text[old_start:old_end],
                new=revision_text[new_start:new_end],
            )
        )
        cursor = new_end + len("\nNEW>>>")

    if not changes:
        raise ValueError("Planner response did not include any Old/New changes.")

    for change in changes:
        if not change.old.strip():
            raise ValueError("A proposed old section is empty.")

        if not change.new.strip():
            raise ValueError("A proposed new section is empty.")

    return changes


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


def _normalize_newlines(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _detect_newline(text: str) -> str:
    crlf_count = text.count("\r\n")
    lf_count = text.count("\n") - crlf_count

    if crlf_count > lf_count:
        return "\r\n"

    return "\n"


def _restore_newlines(text: str, newline: str) -> str:
    if newline == "\n":
        return text

    return text.replace("\n", newline)
