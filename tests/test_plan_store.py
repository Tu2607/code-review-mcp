import tempfile
import unittest
from pathlib import Path

from src.plan_store import (
    read_plan_from_repo,
    write_plan_to_repo,
)


class PlanFileTests(unittest.TestCase):
    def test_write_plan_to_repo_writes_relative_path(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            saved_path = write_plan_to_repo(
                repo_path=temp_dir,
                plan_path="plans/draft.md",
                plan_text="Draft plan",
            )

            self.assertEqual(saved_path, "plans/draft.md")
            self.assertEqual(
                (Path(temp_dir) / "plans" / "draft.md").read_text(encoding="utf-8"),
                "Draft plan",
            )

    def test_write_plan_to_repo_preserves_surrounding_whitespace(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            write_plan_to_repo(
                repo_path=temp_dir,
                plan_path="plans/draft.md",
                plan_text="\nDraft plan\n",
            )

            self.assertEqual(
                (Path(temp_dir) / "plans" / "draft.md").read_text(encoding="utf-8"),
                "\nDraft plan\n",
            )

    def test_write_plan_to_repo_rejects_outside_path(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_path = Path(temp_dir) / "repo"
            repo_path.mkdir()
            outside_path = Path(temp_dir) / "outside.md"

            with self.assertRaisesRegex(ValueError, "inside the repository"):
                write_plan_to_repo(str(repo_path), str(outside_path), "Plan")

    def test_write_plan_to_repo_accepts_250_lines(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            plan_text = "\n".join(f"Line {line}" for line in range(250))

            write_plan_to_repo(temp_dir, "plan.md", plan_text)

            self.assertEqual(
                (Path(temp_dir) / "plan.md").read_text(encoding="utf-8"),
                plan_text,
            )

    def test_write_plan_to_repo_rejects_more_than_250_lines_without_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            plan_path = Path(temp_dir) / "plan.md"
            plan_path.write_text("Existing plan", encoding="utf-8")
            oversized_plan = "\n".join(
                f"Line {line}" for line in range(251)
            )

            with self.assertRaisesRegex(ValueError, "250-line"):
                write_plan_to_repo(temp_dir, "plan.md", oversized_plan)

            self.assertEqual(
                plan_path.read_text(encoding="utf-8"),
                "Existing plan",
            )

    def test_read_plan_from_repo_reads_relative_path(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            plan_path = Path(temp_dir) / "plans" / "sample.md"
            plan_path.parent.mkdir()
            plan_path.write_text("Saved plan", encoding="utf-8")

            plan_text = read_plan_from_repo(temp_dir, "plans/sample.md")

            self.assertEqual(plan_text, "Saved plan")

    def test_read_plan_from_repo_rejects_outside_path(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_path = Path(temp_dir) / "repo"
            repo_path.mkdir()
            outside_path = Path(temp_dir) / "outside.md"
            outside_path.write_text("Outside plan", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "inside the repository"):
                read_plan_from_repo(str(repo_path), str(outside_path))

    def test_read_plan_from_repo_rejects_missing_path(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            with self.assertRaisesRegex(ValueError, "does not exist"):
                read_plan_from_repo(temp_dir, "plans/missing.md")

    def test_read_plan_from_repo_rejects_directory_path(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            plans_dir = Path(temp_dir) / "plans"
            plans_dir.mkdir()

            with self.assertRaisesRegex(ValueError, "is not a file"):
                read_plan_from_repo(temp_dir, "plans")

    def test_read_plan_from_repo_rejects_empty_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            plan_path = Path(temp_dir) / "plan.md"
            plan_path.write_text(" \n\t", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "is empty"):
                read_plan_from_repo(temp_dir, "plan.md")


if __name__ == "__main__":
    unittest.main()
