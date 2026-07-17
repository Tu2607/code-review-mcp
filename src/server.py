from pathlib import Path
from typing import Literal

from mcp.server.fastmcp import FastMCP
from model_runner import run_model_prompt, run_review_prompt
from plan_store import (
    require_value,
    resolve_plan_path,
    write_plan_to_repo,
)
from repo_utils import get_diff, validate_repo_path
from workflow_prompts import (
    build_delegate_plan_prompt,
    build_review_prompt,
    build_revise_plan_prompt,
)


mcp = FastMCP("workflow-mcp")

Agent = Literal["claude", "codex"]
Reviewer = Agent
Planner = Agent
DiffScope = Literal["staged", "unstaged", "uncommitted", "branch"]


def _run_agent_prompt(
    agent: Agent,
    prompt: str,
    repo_path: str,
    model: str | None,
    include_stderr: bool,
) -> str:
    return run_model_prompt(
        agent=agent,
        prompt=prompt,
        model=model,
        repo_path=repo_path,
        include_stderr=include_stderr,
    )


def _run_review_agent_prompt(
    agent: Agent,
    prompt: str,
    repo_path: str,
    model: str | None,
    include_stderr: bool,
) -> str:
    return run_review_prompt(
        agent=agent,
        prompt=prompt,
        model=model,
        repo_path=repo_path,
        include_stderr=include_stderr,
    )


def _relative_plan_path(repo_path: str, plan_path: str, must_exist: bool) -> str:
    resolved_path = resolve_plan_path(
        repo_path=repo_path,
        plan_path=plan_path,
        must_exist=must_exist,
    )
    return resolved_path.relative_to(Path(repo_path).resolve()).as_posix()


@mcp.tool()
def review_changes(
    repo_path: str,
    reviewer: Reviewer = "claude",
    scope: DiffScope = "staged",
    base_branch: str = "main",
    context: str = "",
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

    prompt = build_review_prompt(diff, scope=scope, context=context)
    return _run_review_agent_prompt(
        reviewer,
        prompt,
        repo_path,
        model,
        include_stderr,
    )


@mcp.tool()
def delegate_plan(
    repo_path: str,
    planner: Planner,
    goal: str,
    plan_path: str,
    context: str = "",
    model: str | None = None,
    include_stderr: bool = False,
) -> str:
    """
    Delegate planning for a goal to Claude or Codex and write the draft plan.
    """
    repo_path = validate_repo_path(repo_path)
    goal = require_value(goal, "goal")
    relative_plan_path = _relative_plan_path(
        repo_path=repo_path,
        plan_path=plan_path,
        must_exist=False,
    )

    prompt = build_delegate_plan_prompt(
        planner=planner,
        goal=goal,
        context=context,
    )

    plan = _run_agent_prompt(planner, prompt, repo_path, model, include_stderr)
    saved_path = write_plan_to_repo(
        repo_path=repo_path,
        plan_path=relative_plan_path,
        plan_text=plan,
    )

    return f"Saved plan to: `{saved_path}`\n\n{plan}"


@mcp.tool()
def revise_plan(
    repo_path: str,
    planner: Planner,
    plan_path: str,
    revision_request: str,
    context: str = "",
    model: str | None = None,
    include_stderr: bool = False,
) -> str:
    """
    Revise an existing draft plan file with Claude or Codex.
    """
    repo_path = validate_repo_path(repo_path)
    revision_request = require_value(revision_request, "revision_request")
    relative_plan_path = _relative_plan_path(
        repo_path=repo_path,
        plan_path=plan_path,
        must_exist=True,
    )

    prompt = build_revise_plan_prompt(
        planner=planner,
        plan_path=relative_plan_path,
        revision_request=revision_request,
        context=context,
    )

    revised_plan = _run_agent_prompt(
        planner,
        prompt,
        repo_path,
        model,
        include_stderr,
    )
    saved_path = write_plan_to_repo(
        repo_path=repo_path,
        plan_path=relative_plan_path,
        plan_text=revised_plan,
    )

    return (
        f"Updated plan at: `{saved_path}`\n\n"
        f"{revised_plan}"
    )


if __name__ == "__main__":
    mcp.run()
