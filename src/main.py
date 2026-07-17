import argparse

from model_runner import run_review_prompt
from repo_utils import get_diff, validate_repo_path
from workflow_prompts import build_review_prompt


def arg_parse() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Review git diffs with either Claude or Codex.")
    parser.add_argument("repo_path", nargs="?", default=".", help="Path inside the git repository to review.")
    parser.add_argument("--reviewer", choices=["claude", "codex"], default="claude", help="Choose the AI reviewer to use. Default to Claude.")
    parser.add_argument("--scope", choices=["staged", "unstaged", "uncommitted", "branch"], default="staged", help="Choose the diff scope to review.")
    parser.add_argument("--base-branch", default="main", help="Base branch to use when --scope=branch.")
    parser.add_argument("--context", default="", help="Additional host-provided context for the reviewer.")
    parser.add_argument("--model", type=str, default=None, help="Specify the model to use for the AI reviewer.")
    parser.add_argument("--print-prompt", action="store_true", help="Print the review prompt instead of sending it to the AI reviewer.")
    parser.add_argument("--include-stderr", action="store_true", help="Include stderr output from the AI reviewer command.")
    return parser.parse_args()


def main() -> None:
    args = arg_parse()
    repo_path = validate_repo_path(args.repo_path)
    diff = get_diff(repo_path, scope=args.scope, base_branch=args.base_branch)

    if not diff.strip():
        print(f"No changes found for scope '{args.scope}'.")
        return

    prompt = build_review_prompt(diff, scope=args.scope, context=args.context)

    print(f"Selected reviewer: {args.reviewer}")

    if args.print_prompt:
        print(prompt)
        return

    result = run_review_prompt(
        agent=args.reviewer,
        prompt=prompt,
        model=args.model,
        repo_path=repo_path,
        include_stderr=args.include_stderr,
    )
    print(result)


if __name__ == "__main__":
    main()
