import unittest

from src.workflow_prompts import build_review_prompt


class BuildReviewPromptTests(unittest.TestCase):
    def test_omits_context_section_when_context_empty(self) -> None:
        prompt = build_review_prompt("diff --git a/file b/file")

        self.assertNotIn("Host-provided context:", prompt)

    def test_omits_context_section_when_context_whitespace(self) -> None:
        prompt = build_review_prompt("diff --git a/file b/file", context=" \n\t ")

        self.assertNotIn("Host-provided context:", prompt)

    def test_includes_stripped_context_when_provided(self) -> None:
        prompt = build_review_prompt(
            "diff --git a/file b/file",
            context="\nFocus on API compatibility. \n",
        )

        self.assertIn("Host-provided context:\nFocus on API compatibility.", prompt)
        self.assertIn("Focus on API compatibility.\n\nHere is the diff:", prompt)


if __name__ == "__main__":
    unittest.main()
