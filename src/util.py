from pathlib import Path

def validate_repo_path(path: str) -> str:
    """
    Validate that the provided path is a valid git repository.
    """
    repo_path = Path(path).expanduser().resolve()

    if not repo_path.exists():
        raise ValueError(f"Provided path '{path}' does not exist.")

    if not repo_path.is_dir():
        raise ValueError(f"Provided path '{path}' is not a directory.")
    
    if not (repo_path / ".git").exists():
        raise ValueError(f"Provided path '{path}' is not a git repository (missing .git directory).")
     
    return str(repo_path)