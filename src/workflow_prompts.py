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
