from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts.validate.validate_kb import validate_repository


ROOT = Path(__file__).resolve().parents[1]


def write_note(root: Path, name: str, **overrides: object) -> Path:
    values: dict[str, object] = {
        "id": name.casefold().replace(" ", "-"),
        "title": name,
        "type": "concept",
        "status": "draft",
        "maturity": "seed",
        "domains": "[]",
        "aliases": "[]",
        "related": "[]",
        "prerequisites": "[]",
        "source-citekeys": "[]",
        "source-locators": "[]",
        "generated-by": "human",
        "created": "2026-07-15",
        "last-reviewed": "",
        "body": "# Definition\n\nFixture note.",
    }
    values.update(overrides)
    path = root / "content" / f"{name}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    field_order = (
        "id", "title", "type", "status", "maturity", "domains", "aliases", "related",
        "prerequisites", "source-citekeys", "source-locators", "generated-by", "created",
        "last-reviewed",
    )
    front_matter = "\n".join(f"{field}: {values[field]}" for field in field_order)
    path.write_text(f"---\n{front_matter}\n---\n\n{values['body']}\n", encoding="utf-8")
    return path


def issue_codes(root: Path) -> set[str]:
    return {issue.code for issue in validate_repository(root)}


class ValidatorTests(unittest.TestCase):
    def test_duplicate_id_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(root, "First", id="same-id")
            write_note(root, "Second", id="same-id")
            self.assertIn("duplicate-id", issue_codes(root))

    def test_invalid_type_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(root, "Invalid", type="unsupported")
            self.assertIn("invalid-type", issue_codes(root))

    def test_broken_internal_link_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(root, "Broken", body="# Definition\n\n[[Missing note]]")
            self.assertIn("broken-link", issue_codes(root))

    def test_validated_scientific_note_requires_sources(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(root, "No source", status="validated")
            self.assertIn("missing-source", issue_codes(root))

    def test_codex_note_cannot_be_validated(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(
                root,
                "Codex validated",
                status="validated",
                **{
                    "generated-by": "codex-assisted",
                    "source-citekeys": "[VerifiedSource]",
                    "source-locators": "[p. 1]",
                },
            )
            self.assertIn("codex-status", issue_codes(root))

    def test_idea_cannot_be_validated(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(root, "Validated idea", type="idea", status="validated")
            self.assertIn("research-status", issue_codes(root))

    def test_minimal_valid_fixture_passes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(root, "Valid")
            self.assertEqual([], validate_repository(root))

    def test_repository_examples_pass(self) -> None:
        self.assertEqual([], validate_repository(ROOT))


if __name__ == "__main__":
    unittest.main()

