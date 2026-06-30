import argparse
from reviewer import run_reviewer, get_staged_diff, build_review_prompt

def arg_parse() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Review staged git diff with either Claude or Codex.")
    parser.add_argument("--reviewer", choices=["claude", "codex"], default="claude", help="Choose the AI reviewer to use. Default to Claude.")
    parser.add_argument("--model", type=str, default=None, help="Specify the model to use for the AI reviewer.")
    parser.add_argument("--print-prompt", action="store_true", help="Print the review prompt instead of sending it to the AI reviewer.")
    parser.add_argument("--include-stderr", action="store_false", help="Include stderr output from the AI reviewer command.")
    return parser.parse_args()


def main() -> None:
    args = arg_parse()
    diff = get_staged_diff()

    if not diff.strip():
        print("No staged changes found.")
        return

    prompt = build_review_prompt(diff)

    print(f"Selected reviewer: {args.reviewer}")

    if args.print_prompt:
        print(prompt)
        return
    
    result = run_reviewer(prompt, args.reviewer, args.model, include_stderr=args.include_stderr)
    print(result)


if __name__ == "__main__":
    main()