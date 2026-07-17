from command_runner import run_command_with_stdin


MODEL_COMMAND_TIMEOUT_SEC = 600
CLAUDE_REVIEW_TOOLS = "Read,Grep,Glob"


def run_claude_prompt(
    prompt: str,
    model: str | None = None,
    repo_path: str | None = None,
    include_stderr: bool = False,
) -> str:
    command = ["claude", "-p"]

    if model is not None:
        command = ["claude", "--model", model, "-p"]

    return run_command_with_stdin(
        command,
        prompt,
        timeout_sec=MODEL_COMMAND_TIMEOUT_SEC,
        cwd=repo_path,
        include_stderr=include_stderr,
    )


def run_claude_review_prompt(
    prompt: str,
    model: str | None = None,
    repo_path: str | None = None,
    include_stderr: bool = False,
) -> str:
    command = ["claude"]

    if model is not None:
        command.extend(["--model", model])

    command.extend(
        [
            "--effort",
            "medium",
            "--safe-mode",
            "--tools",
            CLAUDE_REVIEW_TOOLS,
            "--permission-mode",
            "dontAsk",
            "--no-session-persistence",
            "-p",
        ]
    )

    return run_command_with_stdin(
        command,
        prompt,
        timeout_sec=MODEL_COMMAND_TIMEOUT_SEC,
        cwd=repo_path,
        include_stderr=include_stderr,
    )


def run_codex_prompt(
    prompt: str,
    model: str | None = None,
    repo_path: str | None = None,
    include_stderr: bool = False,
) -> str:
    command = ["codex", "exec"]

    if model is not None:
        command.extend(["--config", f"model={model}"])

    command.append("-")

    return run_command_with_stdin(
        command,
        prompt,
        timeout_sec=MODEL_COMMAND_TIMEOUT_SEC,
        cwd=repo_path,
        include_stderr=include_stderr,
    )


def run_codex_review_prompt(
    prompt: str,
    model: str | None = None,
    repo_path: str | None = None,
    include_stderr: bool = False,
) -> str:
    command = ["codex", "exec"]

    if model is not None:
        command.extend(["--config", f"model={model}"])

    command.extend(
        [
            "--config",
            "model_reasoning_effort=medium",
            "--sandbox",
            "read-only",
            "--ephemeral",
            "-",
        ]
    )

    return run_command_with_stdin(
        command,
        prompt,
        timeout_sec=MODEL_COMMAND_TIMEOUT_SEC,
        cwd=repo_path,
        include_stderr=include_stderr,
    )


def run_model_prompt(
    agent: str,
    prompt: str,
    model: str | None = None,
    repo_path: str | None = None,
    include_stderr: bool = False,
) -> str:
    if agent == "claude":
        return run_claude_prompt(prompt, model, repo_path, include_stderr)

    if agent == "codex":
        return run_codex_prompt(prompt, model, repo_path, include_stderr)

    raise ValueError(f"Unknown agent: {agent}")


def run_review_prompt(
    agent: str,
    prompt: str,
    model: str | None = None,
    repo_path: str | None = None,
    include_stderr: bool = False,
) -> str:
    if agent == "claude":
        return run_claude_review_prompt(
            prompt,
            model,
            repo_path,
            include_stderr,
        )

    if agent == "codex":
        return run_codex_review_prompt(
            prompt,
            model,
            repo_path,
            include_stderr,
        )

    raise ValueError(f"Unknown agent: {agent}")
