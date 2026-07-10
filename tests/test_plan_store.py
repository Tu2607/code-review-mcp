import tempfile
import unittest
from pathlib import Path

from src.plan_store import (
    apply_plan_revision,
    parse_plan_changes,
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


class PlanChangeTests(unittest.TestCase):
    def test_parse_plan_changes_extracts_old_new_blocks(self) -> None:
        changes = parse_plan_changes(
            """
## Changed Sections

### Change 1

Old:
<<<OLD
Old section
OLD>>>

New:
<<<NEW
New section
NEW>>>
"""
        )

        self.assertEqual(len(changes), 1)
        self.assertEqual(changes[0].old, "Old section")
        self.assertEqual(changes[0].new, "New section")

    def test_parse_plan_changes_rejects_missing_changes(self) -> None:
        with self.assertRaisesRegex(ValueError, "did not include"):
            parse_plan_changes("No structured changes here.")

    def test_parse_plan_changes_rejects_malformed_pair(self) -> None:
        with self.assertRaisesRegex(ValueError, "Malformed Old/New pair"):
            parse_plan_changes(
                """
Old:
<<<OLD
Old section
OLD>>>
"""
            )

    def test_parse_plan_changes_accepts_markdown_fences_inside_sections(self) -> None:
        changes = parse_plan_changes(
            """
Old:
<<<OLD
Example:
```python
print("old")
```
OLD>>>

New:
<<<NEW
Example:
```python
print("new")
```
NEW>>>
"""
        )

        self.assertIn('print("old")', changes[0].old)
        self.assertIn('print("new")', changes[0].new)

    def test_apply_plan_revision_writes_same_plan_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            plan_path = Path(temp_dir) / "plans" / "draft.md"
            plan_path.parent.mkdir()
            plan_path.write_text("Goal\n\nOld section\n\nTests", encoding="utf-8")

            revised_plan, changes = apply_plan_revision(
                repo_path=temp_dir,
                plan_path="plans/draft.md",
                revision_text="""
## Changed Sections

### Change 1

Old:
<<<OLD
Old section
OLD>>>

New:
<<<NEW
New section
NEW>>>
""",
            )

            self.assertEqual(len(changes), 1)
            self.assertEqual(revised_plan, "Goal\n\nNew section\n\nTests")
            self.assertEqual(plan_path.read_text(encoding="utf-8"), revised_plan)

    def test_apply_plan_revision_applies_multiple_changes_against_original(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            write_plan_to_repo(
                temp_dir,
                "plans/draft.md",
                "Goal\n\nFirst section\n\nSecond section\n\nTests",
            )

            revised_plan, changes = apply_plan_revision(
                repo_path=temp_dir,
                plan_path="plans/draft.md",
                revision_text="""
Old:
<<<OLD
First section
OLD>>>

New:
<<<NEW
Updated first section
NEW>>>

Old:
<<<OLD
Second section
OLD>>>

New:
<<<NEW
Updated second section
NEW>>>
""",
            )

            self.assertEqual(len(changes), 2)
            self.assertEqual(
                revised_plan,
                "Goal\n\nUpdated first section\n\nUpdated second section\n\nTests",
            )

    def test_apply_plan_revision_rejects_cascading_change(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            write_plan_to_repo(temp_dir, "plans/draft.md", "First section")

            with self.assertRaisesRegex(ValueError, "not found"):
                apply_plan_revision(
                    repo_path=temp_dir,
                    plan_path="plans/draft.md",
                    revision_text="""
Old:
<<<OLD
First section
OLD>>>

New:
<<<NEW
Second section
NEW>>>

Old:
<<<OLD
Second section
OLD>>>

New:
<<<NEW
Third section
NEW>>>
""",
                )

    def test_apply_plan_revision_normalizes_crlf_revision_blocks(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            write_plan_to_repo(temp_dir, "plans/draft.md", "Old section")

            revised_plan, _ = apply_plan_revision(
                repo_path=temp_dir,
                plan_path="plans/draft.md",
                revision_text=(
                    "Old:\r\n<<<OLD\r\nOld section\r\nOLD>>>\r\n\r\n"
                    "New:\r\n<<<NEW\r\nNew section\r\nNEW>>>"
                ),
            )

            self.assertEqual(revised_plan, "New section")

    def test_apply_plan_revision_preserves_crlf_plan_newlines(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            plan_path = Path(temp_dir) / "plans" / "draft.md"
            plan_path.parent.mkdir()
            plan_path.write_text("Goal\r\n\r\nOld section\r\n", encoding="utf-8")

            revised_plan, _ = apply_plan_revision(
                repo_path=temp_dir,
                plan_path="plans/draft.md",
                revision_text="""
Old:
<<<OLD
Old section
OLD>>>

New:
<<<NEW
New section
NEW>>>
""",
            )

            self.assertEqual(revised_plan, "Goal\r\n\r\nNew section\r\n")
            with plan_path.open("r", encoding="utf-8", newline="") as plan_file:
                self.assertEqual(plan_file.read(), revised_plan)

    def test_apply_plan_revision_rejects_missing_old_section(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            write_plan_to_repo(temp_dir, "plans/draft.md", "Existing plan")

            with self.assertRaisesRegex(ValueError, "not found"):
                apply_plan_revision(
                    repo_path=temp_dir,
                    plan_path="plans/draft.md",
                    revision_text="""
Old:
<<<OLD
Missing section
OLD>>>

New:
<<<NEW
Replacement
NEW>>>
""",
                )

    def test_apply_plan_revision_rejects_duplicate_old_section(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            write_plan_to_repo(temp_dir, "plans/draft.md", "Repeat\n\nRepeat")

            with self.assertRaisesRegex(ValueError, "multiple"):
                apply_plan_revision(
                    repo_path=temp_dir,
                    plan_path="plans/draft.md",
                    revision_text="""
Old:
<<<OLD
Repeat
OLD>>>

New:
<<<NEW
Replacement
NEW>>>
""",
                )


if __name__ == "__main__":
    unittest.main()
