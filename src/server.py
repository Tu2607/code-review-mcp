from typing import Literal

from mcp.server.fastmcp import FastMCP
from util import validate_repo_path
from reviewer import build_review_prompt, get_staged_diff, run_reviewer


mcp = FastMCP("code-review-mcp")

Reviewer = Literal["claude", "codex"]

@mcp.tool()
def review_staged_changes(
    repo_path: str,
    reviewer: Reviewer = "claude",
    model: str | None = None,
    include_stderr: bool = False,
) -> str:
    """
    Review the staged git diff in the current repository using Claude or Codex.
    """
    repo_path = validate_repo_path(repo_path)
    diff = get_staged_diff(repo_path)

    if not diff.strip():
        return "No staged changes found."

    prompt = build_review_prompt(diff)
    return run_reviewer(prompt, reviewer, model, repo_path, include_stderr=include_stderr)


if __name__ == "__main__":
    mcp.run()