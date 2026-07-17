import unittest
from unittest.mock import patch

from src.model_runner import run_model_prompt, run_review_prompt


class RunReviewPromptTests(unittest.TestCase):
    @patch("src.model_runner.run_command_with_stdin")
    def test_claude_review_uses_bounded_medium_effort_command(self, run_command) -> None:
        run_command.return_value = "review findings"

        result = run_review_prompt(
            agent="claude",
            prompt="review this diff",
            model="opus",
            repo_path="/repo",
            include_stderr=False,
        )

        self.assertEqual("review findings", result)
        run_command.assert_called_once_with(
            [
                "claude",
                "--model",
                "opus",
                "--effort",
                "medium",
                "--safe-mode",
                "--tools",
                "Read,Grep,Glob",
                "--permission-mode",
                "dontAsk",
                "--no-session-persistence",
                "-p",
            ],
            "review this diff",
            timeout_sec=600,
            cwd="/repo",
            include_stderr=False,
        )

    @patch("src.model_runner.run_command_with_stdin")
    def test_codex_review_uses_bounded_medium_effort_command(self, run_command) -> None:
        run_command.return_value = "review findings"

        result = run_review_prompt(
            agent="codex",
            prompt="review this diff",
            model="gpt-5",
            repo_path="/repo",
        )

        self.assertEqual("review findings", result)
        run_command.assert_called_once_with(
            [
                "codex",
                "exec",
                "--config",
                "model=gpt-5",
                "--config",
                "model_reasoning_effort=medium",
                "--sandbox",
                "read-only",
                "--ephemeral",
                "-",
            ],
            "review this diff",
            timeout_sec=600,
            cwd="/repo",
            include_stderr=False,
        )

    def test_unknown_reviewer_raises(self) -> None:
        with self.assertRaises(ValueError):
            run_review_prompt(agent="unknown", prompt="review this diff")

    @patch("src.model_runner.run_command_with_stdin")
    def test_codex_non_review_prompt_keeps_standard_command(self, run_command) -> None:
        run_command.return_value = "delegated result"

        result = run_model_prompt(
            agent="codex",
            prompt="plan this change",
            repo_path="/repo",
        )

        self.assertEqual("delegated result", result)
        run_command.assert_called_once_with(
            ["codex", "exec", "-"],
            "plan this change",
            timeout_sec=600,
            cwd="/repo",
            include_stderr=False,
        )


if __name__ == "__main__":
    unittest.main()
