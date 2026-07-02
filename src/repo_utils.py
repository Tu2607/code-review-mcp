from pathlib import Path

from command_runner import run_command


def validate_repo_path(path: str) -> str:
    """
    Validate that the provided path exists and is inside a git repository.
    """
    repo_path = Path(path).expanduser().resolve()

    if not repo_path.exists():
        raise ValueError(f"Provided path '{path}' does not exist.")

    if not repo_path.is_dir():
        raise ValueError(f"Provided path '{path}' is not a directory.")

    try:
        git_root = run_command(
            ["git", "rev-parse", "--show-toplevel"],
            timeout_sec=30,
            cwd=str(repo_path),
        )
    except RuntimeError as exc:
        raise ValueError(
            f"Provided path '{path}' is not inside a git repository."
        ) from exc

    return git_root


def get_diff(
    repo_path: str,
    scope: str = "staged",
    base_branch: str = "main",
) -> str:
    if scope == "staged":
        command = ["git", "diff", "--cached"]
    elif scope == "unstaged":
        command = ["git", "diff"]
    elif scope == "uncommitted":
        command = ["git", "diff", "HEAD"]
    elif scope == "branch":
        command = ["git", "diff", f"{base_branch}...HEAD"]
    else:
        raise ValueError(f"Unknown diff scope: {scope}")

    return run_command(command, timeout_sec=30, cwd=repo_path)


def get_staged_diff(repo_path: str) -> str:
    return get_diff(repo_path, scope="staged")
