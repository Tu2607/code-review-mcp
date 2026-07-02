from model_runner import run_model_prompt
from repo_utils import get_staged_diff


def build_review_prompt(diff: str, scope: str = "staged") -> str:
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

Here is the diff:

```diff
{diff}
```
""".strip()


def run_claude_review(
    prompt: str,
    model: str | None = None,
    repo_path: str | None = None,
    include_stderr: bool = False,
) -> str:
    return run_model_prompt("claude", prompt, model, repo_path, include_stderr)


def run_codex_review(
    prompt: str,
    model: str | None = None,
    repo_path: str | None = None,
    include_stderr: bool = False,
) -> str:
    return run_model_prompt("codex", prompt, model, repo_path, include_stderr)


def run_reviewer(
    prompt: str,
    reviewer: str,
    model: str | None = None,
    repo_path: str | None = None,
    include_stderr: bool = False,
) -> str:
    if reviewer == "claude":
        return run_claude_review(prompt, model, repo_path, include_stderr)
    elif reviewer == "codex":
        return run_codex_review(prompt, model, repo_path, include_stderr)
    else:
        raise ValueError(f"Unknown reviewer: {reviewer}")
