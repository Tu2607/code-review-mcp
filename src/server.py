from typing import Literal

from mcp.server.fastmcp import FastMCP
from model_runner import run_model_prompt
from plan_store import save_plan_to_repo
from repo_utils import get_diff, validate_repo_path
from workflow_prompts import build_delegate_plan_prompt, build_review_prompt


mcp = FastMCP("workflow-mcp")

Reviewer = Literal["claude", "codex"]
Planner = Literal["claude", "codex"]
DiffScope = Literal["staged", "unstaged", "uncommitted", "branch"]

@mcp.tool()
def review_changes(
    repo_path: str,
    reviewer: Reviewer = "claude",
    scope: DiffScope = "staged",
    base_branch: str = "main",
    model: str | None = None,
    include_stderr: bool = False,
) -> str:
    """
    Review a git diff in the target repository using Claude or Codex.
    """
    repo_path = validate_repo_path(repo_path)
    diff = get_diff(repo_path, scope=scope, base_branch=base_branch)

    if not diff.strip():
        return f"No changes found for scope '{scope}'."

    prompt = build_review_prompt(diff, scope=scope)
    return run_model_prompt(
        agent=reviewer,
        prompt=prompt,
        model=model,
        repo_path=repo_path,
        include_stderr=include_stderr,
    )


@mcp.tool()
def delegate_plan(
    repo_path: str,
    planner: Planner,
    goal: str,
    context: str = "",
    model: str | None = None,
    include_stderr: bool = False,
    save_plan: bool = True,
    plan_name: str | None = None,
) -> str:
    """
    Delegate planning for a goal to Claude or Codex without implementing code.
    """
    repo_path = validate_repo_path(repo_path)

    prompt = build_delegate_plan_prompt(
        planner=planner,
        goal=goal,
        context=context,
    )

    plan = run_model_prompt(
        agent=planner,
        prompt=prompt,
        model=model,
        repo_path=repo_path,
        include_stderr=include_stderr,
    )

    if not save_plan:
        return plan

    try:
        saved_path = save_plan_to_repo(
            repo_path=repo_path,
            plan_text=plan,
            goal=goal,
            planner=planner,
            plan_name=plan_name,
        )
    except Exception as exc:
        return f"Warning: failed to save plan: {exc}\n\n{plan}"

    return f"Saved plan to: `{saved_path}`\n\n{plan}"


if __name__ == "__main__":
    mcp.run()
