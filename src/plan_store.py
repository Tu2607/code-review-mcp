import re
from pathlib import Path


def save_plan_to_repo(
    repo_path: str,
    plan_text: str,
    goal: str,
    planner: str,
    plan_name: str | None = None,
) -> str:
    plans_dir = Path(repo_path) / "plans"
    plans_dir.mkdir(parents=True, exist_ok=True)

    base_name = _safe_plan_slug(plan_name or goal)
    filename = f"{base_name}-{planner}-plan.md"
    path = _next_available_path(plans_dir / filename)
    path.write_text(plan_text, encoding="utf-8")

    return str(path.relative_to(repo_path))


def _safe_plan_slug(value: str) -> str:
    slug = value.lower()
    slug = re.sub(r"\s+", "-", slug)
    slug = re.sub(r"[^a-z0-9_-]+", "", slug)
    slug = re.sub(r"-{2,}", "-", slug)
    slug = slug.strip("-_")

    if not slug:
        slug = "delegated"

    return slug[:80].strip("-_") or "delegated"


def _next_available_path(path: Path) -> Path:
    if not path.exists():
        return path

    stem = path.stem
    suffix = path.suffix
    parent = path.parent

    index = 2
    while True:
        candidate = parent / f"{stem}-{index}{suffix}"
        if not candidate.exists():
            return candidate
        index += 1
