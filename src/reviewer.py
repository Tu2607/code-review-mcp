import subprocess

def run_command_with_stdin(
    args: list[str],
    input_text: str,
    timeout_sec: int = 300,
    max_output_chars: int = 200000,
    cwd: str | None = None,
    include_stderr: bool = False,
) -> str:
    result = subprocess.run(
        args,
        cwd=cwd,
        input=input_text,
        text=True,
        capture_output=True,
        timeout=timeout_sec,
        check=False,
    )

    stdout = result.stdout.strip()
    stderr = result.stderr.strip()

    if result.returncode != 0:
        raise RuntimeError(
            f"Command {args} failed with return code {result.returncode}. "
            f"Stderr: {stderr}"
        )

    output = stdout 
    
    if stderr and include_stderr:
        output += f"\n\n[Stderr]:\n{stderr}"

    if len(output) > max_output_chars:
        output = output[:max_output_chars] + "\n\n[Output truncated due to length]"

    return output

def run_command(
    args: list[str],
    timeout_sec: int = 300, 
    max_output_chars: int = 200000, 
    cwd: str | None = None, 
    include_stderr: bool = False) -> str:
    result = subprocess.run(
        args,
        text=True,
        capture_output=True,
        timeout=timeout_sec,
        check=False,
        cwd=cwd,
    )
    stdout = result.stdout.strip()
    stderr = result.stderr.strip()

    if result.returncode != 0:
        raise RuntimeError(f"Command {args} failed with return code {result.returncode}. Stderr: {stderr}")

    output = stdout 
    
    if stderr and include_stderr:
        output += f"\n\n[Stderr]:\n{stderr}"

    if len(output) > max_output_chars:
        output = output[:max_output_chars] + "\n\n[Output truncated due to length]"

    return output


def get_staged_diff(repo: str) -> str:
    return run_command(["git", "diff", "--cached"], timeout_sec=30, cwd=repo)

def build_review_prompt(diff: str) -> str:
    return f"""
You are reviewing a staged git diff in this repository.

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

Here is the diff:

```diff
{diff}
```
""".strip()


def run_claude_review(prompt: str, model: str | None = None, repo_path: str | None = None, include_stderr: bool = False) -> str:
    command = ["claude", "-p"]

    if model is not None:
        command = ["claude", "--model", model, "-p"]

    return run_command_with_stdin(command, prompt, timeout_sec=300, cwd=repo_path, include_stderr=include_stderr)

def run_codex_review(prompt: str, model: str | None = None, repo_path: str | None = None, include_stderr: bool = False) -> str:
    command = ["codex", "exec"]
    if model is not None:
        command.extend(["--config", f"model={model}"])
    
    command.append("-")
    
    return run_command_with_stdin(command, prompt, timeout_sec=300, cwd=repo_path, include_stderr=include_stderr)

def run_reviewer(prompt: str, reviewer: str, model: str | None = None, repo_path: str | None = None, include_stderr: bool = False) -> str:
    if reviewer == "claude":
        return run_claude_review(prompt, model, repo_path, include_stderr)
    elif reviewer == "codex":
        return run_codex_review(prompt, model, repo_path, include_stderr)
    else:
        raise ValueError(f"Unknown reviewer: {reviewer}")

