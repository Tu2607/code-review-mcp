# AGENTS.md

## Project Identity

This repository implements `workflow-mcp`, a stage-addressable MCP server for local development workflows.

The server is intentionally not a full workflow orchestrator. It exposes independent MCP tools for specific workflow phases so a host LLM can call only the phase it needs, then return control to the user or host agent.

The MCP server identity is:

```text
workflow-mcp
```

## Current Shape

Get user permission before starting any edits.

The server entrypoint is `src/server.py` and uses `FastMCP`.

The current tool surface is:

```text
delegate_plan
revise_plan
review_changes
```

All tools:

- validate `repo_path`
- resolve it to the git repository root
- run delegated local agent commands with the target repository as subprocess `cwd`
- support Claude and Codex as delegated agents
- accept an optional `model`
- default `include_stderr` to `False`

Agent execution is centralized in `src/model_runner.py`.

Prompt construction is centralized in `src/workflow_prompts.py`.

Repository and git helpers live in `src/repo_utils.py`.

Plan persistence lives in `src/plan_store.py`.

Subprocess execution and output truncation live in `src/command_runner.py`.

## Supported Workflow Phases

### Planning

Planning is exposed through:

```text
delegate_plan
revise_plan
```

`delegate_plan` purpose:

Delegate planning for a host-provided goal to either Claude or Codex without implementing code.

Inputs:

- `repo_path`
- `planner`: `claude` or `codex`
- `goal`
- `plan_path`
- `context`
- `model`
- `include_stderr`

Behavior:

1. Validate and normalize the target repository path.
2. Validate that `plan_path` resolves inside the target repository.
3. Build a planning prompt using `build_delegate_plan_prompt`.
4. Ask the delegated planner to use its work/planning mode.
5. Write the generated plan to `plan_path`.
6. Return the saved path and generated plan.

`plan_path` is required. If the host LLM does not know where to put the draft plan, it must ask the user before calling `delegate_plan`.

Plan revision is exposed through:

```text
revise_plan
```

Purpose:

Revise an existing plan through Claude or Codex without implementing code.

Inputs:

- `repo_path`
- `planner`: `claude` or `codex`
- `revision_request`
- `plan_path`
- `context`
- `model`
- `include_stderr`

`plan_path` is required and must resolve inside the target repository.

Behavior:

1. Validate and normalize the target repository path.
2. Validate that `plan_path` resolves inside the target repository and points to an existing draft plan file.
3. Build a revision prompt using `build_revise_plan_prompt`, passing the repository-relative `plan_path` and host-provided revision request.
4. Ask the delegated planner to read the draft plan file and return exact old/new replacement blocks.
5. Apply each old/new replacement centrally in the MCP server only when the old block matches exactly once.
6. Write the revised plan back to the same `plan_path`.
7. Return the planner's change blocks and the updated plan text.

Revision prompts must ask for old/new replacement blocks in this shape:

```text
Old:
<<<OLD
exact existing section text
OLD>>>

New:
<<<NEW
replacement section text
NEW>>>
```

Planning must not edit code, run implementation, approve work, or chain into another phase automatically. Planning tools may write or update the explicit draft plan file at `plan_path`.

### Review

Review is exposed through:

```text
review_changes
```

Purpose:

Review a selected git diff directly with Claude or Codex.

Inputs:

- `repo_path`
- `reviewer`: `claude` or `codex`
- `scope`: `staged`, `unstaged`, `uncommitted`, or `branch`
- `base_branch`
- `context`
- `model`
- `include_stderr`

Diff scopes:

```text
staged      -> git diff --cached
unstaged    -> git diff
uncommitted -> git diff HEAD
branch      -> git diff <base_branch>...HEAD
```

Behavior:

1. Validate and normalize the target repository path.
2. Collect the requested git diff.
3. Return a clear no-changes message when the diff is empty.
4. Build a review prompt using `build_review_prompt`, including host-provided context when supplied.
5. Invoke the delegated reviewer through `run_model_prompt`.
6. Return the review findings.

Review must stay focused on the provided diff. It should not implement fixes or start a review-fix loop.

## Execution Model

Claude is invoked as:

```text
claude -p
```

With a model:

```text
claude --model <model> -p
```

Codex is invoked as:

```text
codex exec -
```

With a model:

```text
codex exec --config model=<model> -
```

Prompts are passed through stdin. Stdout is returned to the MCP caller. Stderr is included only when `include_stderr=True`, except command failures include stderr in the raised error.

Command output is truncated by `src/command_runner.py` when it exceeds the configured maximum output length.

## Design Boundaries

Keep this MCP stage-addressable.

Do not add automatic chaining between planning, implementation, testing, and review unless the project explicitly changes direction.

Do not make `delegate_plan` perform implementation.

Do not make `review_changes` modify files.

Prefer adding new workflow phases as new independent MCP tools.

Prefer keeping prompts in `src/workflow_prompts.py`.

Prefer keeping local model CLI invocation in `src/model_runner.py`.

Prefer keeping git/repository operations in `src/repo_utils.py`.

## Current Out of Scope

- delegated implementation
- delegated testing
- automatic plan approval
- automatic workflow orchestration
- automatic review-fix loops
- GitHub automation
- deployment or hosted execution
