def build_review_prompt(
    diff: str,
    scope: str = "staged",
    context: str = "",
) -> str:
    context_section = ""
    stripped_context = context.strip()
    if stripped_context:
        context_section = f"""Here is the passed through context:
Host-provided context:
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


def build_revise_plan_prompt(
    planner: str,
    plan_path: str,
    revision_request: str,
    context: str = "",
) -> str:
    if planner == "codex":
        return build_codex_revise_plan_prompt(plan_path, revision_request, context)

    if planner == "claude":
        return build_claude_revise_plan_prompt(plan_path, revision_request, context)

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


def build_codex_revise_plan_prompt(
    plan_path: str,
    revision_request: str,
    context: str = "",
) -> str:
    context_section = _build_context_section(context)

    return f"""
Use $work phase=planning.

You are revising an existing draft plan/spec. Gather this repository's context through the AGENTS.md before revising.

Read the draft plan from this repository-relative path:
{plan_path}

Revision request:
{revision_request}

{context_section}
Return exact old/new replacement blocks for the sections that must change. The old block must match the draft plan text exactly once. Do not edit files. Do not implement code.

Use this exact structure:

## Changed Sections

### Change 1

Old:
<<<OLD
exact existing section text
OLD>>>

New:
<<<NEW
replacement section text
NEW>>>

## Notes
- ...
""".strip()


def build_claude_revise_plan_prompt(
    plan_path: str,
    revision_request: str,
    context: str = "",
) -> str:
    context_section = _build_context_section(context)

    return f"""
Use the work skill phase=plan in MCP-friendly delegated mode.

You are revising an existing draft plan/spec. Gather this repository's context through the AGENTS.md before revising.

Read the draft plan from this repository-relative path:
{plan_path}

Revision request:
{revision_request}

{context_section}
Return exact old/new replacement blocks for the sections that must change. The old block must match the draft plan text exactly once. Do not edit files. Do not implement code.

Use this exact structure:

## Changed Sections

### Change 1

Old:
<<<OLD
exact existing section text
OLD>>>

New:
<<<NEW
replacement section text
NEW>>>

## Notes
- ...
""".strip()


def _build_context_section(context: str) -> str:
    stripped_context = context.strip()

    if not stripped_context:
        return ""

    return f"""Host-provided context:
{stripped_context}
"""
