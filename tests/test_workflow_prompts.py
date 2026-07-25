import unittest

from src.workflow_prompts import build_review_prompt, build_revise_plan_prompt


class BuildReviewPromptTests(unittest.TestCase):
    def test_omits_context_section_when_context_empty(self) -> None:
        prompt = build_review_prompt("diff --git a/file b/file")

        self.assertNotIn("Host-provided context:", prompt)
        self.assertNotIn("Here is the passed through context:", prompt)

    def test_omits_context_section_when_context_whitespace(self) -> None:
        prompt = build_review_prompt("diff --git a/file b/file", context=" \n\t ")

        self.assertNotIn("Host-provided context:", prompt)
        self.assertNotIn("Here is the passed through context:", prompt)

    def test_includes_stripped_context_when_provided(self) -> None:
        prompt = build_review_prompt(
            "diff --git a/file b/file",
            context="\nFocus on API compatibility. \n",
        )

        self.assertIn("Host-provided context:\nFocus on API compatibility.", prompt)
        self.assertIn("Focus on API compatibility.\n\nHere is the diff:", prompt)

    def test_limits_repository_context_gathering(self) -> None:
        prompt = build_review_prompt("diff --git a/file b/file")

        self.assertIn(
            "Use repository tools only to answer a concrete question raised by the diff",
            prompt,
        )
        self.assertIn("direct callers, and relevant tests", prompt)
        self.assertIn("Do not perform a broad repository audit", prompt)
        self.assertIn("delegate to subagents", prompt)
        self.assertIn("run tests or build commands", prompt)
        self.assertIn("do not report findings unrelated to the diff", prompt)

    def test_states_scope_and_repository_guidance(self) -> None:
        prompt = build_review_prompt("diff --git a/file b/file", scope="branch")

        self.assertIn("You are reviewing a branch git diff.", prompt)
        self.assertIn("Read AGENTS.md", prompt)
        self.assertIn("Review only behavior introduced or changed by the diff", prompt)

    def test_requires_all_review_sections_in_order(self) -> None:
        prompt = build_review_prompt("diff --git a/file b/file")

        sections = ["## Critical", "## Major", "## Minor", "## Tests to Add"]
        positions = []
        for section in sections:
            self.assertIn(section, prompt)
            positions.append(prompt.index(section))

        self.assertEqual(positions, sorted(positions))
        self.assertIn('write "- None found." for an empty section', prompt)

    def test_retains_review_focus_areas(self) -> None:
        prompt = build_review_prompt("diff --git a/file b/file")

        for focus in (
            "correctness bugs",
            "concurrency bugs",
            "error handling",
            "security and safety issues",
            "code smells",
            "missing or weak tests",
            "over-engineering",
        ):
            self.assertIn(focus, prompt)

    def test_embeds_diff_in_fenced_block(self) -> None:
        prompt = build_review_prompt("diff --git a/file b/file")

        self.assertIn("Here is the diff:\n\n```diff\ndiff --git a/file b/file\n```", prompt)

    def test_instructions_stay_concise(self) -> None:
        diff = "diff --git a/file b/file"
        prompt = build_review_prompt(diff)
        instructions = prompt.replace(diff, "")

        # Guards against the prompt regrowing into a long, bullet-heavy brief.
        content_lines = [line for line in instructions.splitlines() if line.strip()]
        self.assertLessEqual(len(content_lines), 18)
        self.assertLessEqual(len(instructions), 1200)


class BuildRevisePlanPromptTests(unittest.TestCase):
    def test_codex_prompt_requests_planning_revision(self) -> None:
        prompt = build_revise_plan_prompt(
            "codex",
            plan_path="plans/draft.md",
            revision_request="Add tests",
            context="Use unittest.",
        )

        self.assertIn("Use $work phase=planning.", prompt)
        self.assertIn("Read the draft plan from this repository-relative path:", prompt)
        self.assertIn("plans/draft.md", prompt)
        self.assertIn("Revision request:\nAdd tests", prompt)
        self.assertIn("Host-provided context:\nUse unittest.", prompt)
        self.assertIn("Return the complete revised plan/spec only.", prompt)
        self.assertIn("Do not implement code.", prompt)
        self.assertIn("Do not edit files.", prompt)
        self.assertIn("Keep the plan to 250 lines or less.", prompt)
        self.assertNotIn("<<<OLD", prompt)
        self.assertNotIn("<<<NEW", prompt)

    def test_claude_prompt_requests_planning_revision(self) -> None:
        prompt = build_revise_plan_prompt(
            "claude",
            plan_path="plans/draft.md",
            revision_request="Tighten scope",
        )

        self.assertIn("Use the work skill phase=plan", prompt)
        self.assertIn("plans/draft.md", prompt)
        self.assertIn("Revision request:\nTighten scope", prompt)
        self.assertIn("Return the complete revised plan/spec only.", prompt)
        self.assertIn("Do not implement code.", prompt)
        self.assertIn("Do not edit files.", prompt)
        self.assertIn("Keep the plan to 250 lines or less.", prompt)
        self.assertNotIn("<<<OLD", prompt)
        self.assertNotIn("<<<NEW", prompt)
        self.assertNotIn("Host-provided context:", prompt)

    def test_unknown_planner_raises(self) -> None:
        with self.assertRaises(ValueError):
            build_revise_plan_prompt(
                "unknown",
                plan_path="plans/draft.md",
                revision_request="Revise it",
            )


if __name__ == "__main__":
    unittest.main()
