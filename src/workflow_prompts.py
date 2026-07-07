def build_review_prompt(
    diff: str,
    scope: str = "staged",
    context: str = "",
) -> str:
    context_section = ""
    stripped_context = context.strip()
    if stripped_context:
        context_section = f"""Host-provided context:
{stripped_context}

"""

    return f"""
You are reviewing a {scope} git diff. Gather this repository's context through the AGENTS.md before reviewing.

Review only the diff. Prioritize real issues over style opinions.

Focus on:
- correctness bugs
- concurrency bugs
- error handling
- security issues
- code smells
- missing or weak tests
- over-engineering

Return concise markdown with this exact structure, include recommendations for each issue:

## Critical
- ...

## Major
- ...

## Minor
- ...

## Tests to Add
- ...

If there are no issues in a section, write "- None found."

Here is the passed through context:
{context_section}

Here is the diff:

```diff
{diff}
```
""".strip()


def build_delegate_plan_prompt(
    planner: str,
    goal: str,
    context: str = "",
) -> str:
    if planner == "codex":
        return build_codex_plan_prompt(goal, context)

    if planner == "claude":
        return build_claude_plan_prompt(goal, context)

    raise ValueError(f"Unknown planner: {planner}")


def build_codex_plan_prompt(goal: str, context: str = "") -> str:
    return f"""
Use $work phase=planning.

Goal:
{goal}

Host-provided context:
{context}

Return the plan/spec and open questions only. Do not implement code.
""".strip()


def build_claude_plan_prompt(goal: str, context: str = "") -> str:
    return f"""
Use the work skill phase=plan in MCP-friendly delegated mode.

Goal:
{goal}

Host-provided context:
{context}

Return the plan/spec and open questions only. Do not implement code.
""".strip()
