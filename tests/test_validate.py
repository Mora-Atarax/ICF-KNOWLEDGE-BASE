from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts.kb import load_notes
from scripts.validate.validate_kb import REQUIRED_DIRECTORIES, validate_repository


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_NOTE_DIRECTORY = "content/10-knowledge/foundations/plasma-waves"


def initialize_structure(root: Path) -> None:
    for directory in REQUIRED_DIRECTORIES:
        (root / directory).mkdir(parents=True, exist_ok=True)


def write_note(
    root: Path,
    name: str,
    *,
    directory: str = DEFAULT_NOTE_DIRECTORY,
    extra_fields: dict[str, object] | None = None,
    **overrides: object,
) -> Path:
    initialize_structure(root)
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
    path = root / directory / f"{name}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    field_order = (
        "id", "title", "type", "status", "maturity", "domains", "aliases", "related",
        "prerequisites", "source-citekeys", "source-locators", "generated-by", "created",
        "last-reviewed",
    )
    lines: list[str] = []
    for field in field_order:
        lines.append(f"{field}: {values[field]}")
        if field == "type":
            for key, value in (extra_fields or {}).items():
                lines.append(f"{key}: {value}")
    front_matter = "\n".join(lines)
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
                    "source-locators": '["VerifiedSource: p. 1"]',
                },
            )
            self.assertIn("codex-status", issue_codes(root))

    def test_idea_cannot_be_validated(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(root, "Validated idea", type="idea", status="validated")
            self.assertIn("research-status", issue_codes(root))

    def test_topic_directory_accepts_multiple_types(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            topic = "content/10-knowledge/laser-plasma-interaction/sbs"
            write_note(root, "SBS concept", directory=topic, type="concept")
            write_note(root, "SBS equation", directory=topic, type="equation")
            self.assertEqual([], validate_repository(root))

    def test_multiple_sources_can_support_one_note(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(
                root,
                "Cross supported",
                **{
                    "source-citekeys": "[Kruer1988, LPI-course-slides]",
                    "source-locators": '["Kruer1988: Chapter 7", "LPI-course-slides: Slide 18"]',
                },
            )
            self.assertEqual([], validate_repository(root))

    def test_locator_citekey_mismatch_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(
                root,
                "Mismatch",
                **{
                    "source-citekeys": "[KnownSource]",
                    "source-locators": '["OtherSource: p. 3"]',
                },
            )
            self.assertIn("locator-citekey-mismatch", issue_codes(root))

    def test_draft_locator_may_be_pending(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(
                root,
                "Pending locator",
                **{
                    "source-citekeys": "[KnownSource]",
                    "source-locators": '["KnownSource: TODO: confirm exact page"]',
                },
            )
            self.assertEqual([], validate_repository(root))

    def test_reviewed_locator_cannot_be_pending(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(
                root,
                "Reviewed pending locator",
                status="reviewed",
                **{
                    "source-citekeys": "[KnownSource]",
                    "source-locators": '["KnownSource: NEEDS HUMAN REVIEW: exact page"]',
                },
            )
            self.assertIn("unresolved-source-locator", issue_codes(root))

    def test_missing_local_image_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(root, "Missing image", body="# Figure\n\n![missing](assets/figures/missing.png)")
            self.assertIn("missing-local-image", issue_codes(root))

    def test_existing_obsidian_image_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            image = root / "assets" / "figures" / "example.png"
            image.parent.mkdir(parents=True, exist_ok=True)
            image.write_bytes(b"fixture")
            write_note(root, "Existing image", body="# Figure\n\n![[assets/figures/example.png]]")
            self.assertEqual([], validate_repository(root))

    def test_formal_note_cannot_link_to_build(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(root, "Build link", body="# Draft\n\n[[build/ingest/source/raw.md]]")
            self.assertIn("build-link", issue_codes(root))

    def test_source_binary_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(root, "Valid")
            (root / "source.pdf").write_bytes(b"fixture")
            self.assertIn("tracked-source-binary", issue_codes(root))

    def test_source_fragment_requires_complete_parent_source(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(
                root,
                "Orphan fragment",
                directory="content/20-evidence/sources/slides",
                type="source",
                extra_fields={"subtype": "source-fragment"},
            )
            self.assertIn("source-fragment-parent", issue_codes(root))

    def test_source_fragment_with_parent_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(
                root,
                "Complete source",
                directory="content/20-evidence/sources/slides",
                type="source",
                extra_fields={"subtype": "slide-deck"},
            )
            write_note(
                root,
                "Checked fragment",
                directory="content/20-evidence/sources/slides",
                type="source",
                extra_fields={"subtype": "source-fragment"},
                related='["[[Complete source]]"]',
            )
            self.assertEqual([], validate_repository(root))

    def test_legacy_type_directory_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(root, "Legacy", directory="content/10-concepts")
            self.assertIn("legacy-note-directory", issue_codes(root))

    def test_missing_topic_directory_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "content").mkdir()
            self.assertIn("missing-directory", issue_codes(root))

    def test_minimal_valid_fixture_passes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(root, "Valid")
            self.assertEqual([], validate_repository(root))

    def test_repository_examples_pass(self) -> None:
        self.assertEqual([], validate_repository(ROOT))

    def test_repository_example_chain_keeps_ids_and_new_paths(self) -> None:
        notes, parse_errors = load_notes(ROOT)
        self.assertEqual([], parse_errors)
        paths_by_id = {str(note.metadata["id"]): note.relative_path for note in notes}
        expected = {
            "concept-ion-acoustic-wave": "content/10-knowledge/foundations/plasma-waves/离子声波.md",
            "concept-beam-target-coupling-efficiency": "content/10-knowledge/laser-target-coupling/束靶耦合效率.md",
            "equation-sbs-three-wave-matching": "content/10-knowledge/laser-plasma-interaction/sbs/SBS三波匹配条件.md",
            "process-stimulated-brillouin-scattering": "content/10-knowledge/laser-plasma-interaction/sbs/受激布里渊散射.md",
            "process-laser-plasma-interaction": "content/10-knowledge/laser-plasma-interaction/激光等离子体相互作用.md",
            "diagnostic-backscatter-spectroscopy": "content/10-knowledge/diagnostics-and-data-analysis/背向散射光谱诊断.md",
            "experiment-placeholder-sbs": "content/20-evidence/experiments/示例SBS实验.md",
            "question-controls-of-sbs-reflectivity": "content/30-research/questions/SBS反射率的控制因素.md",
            "idea-angle-resolved-scattering-energy-transfer": "content/30-research/ideas/利用角分辨散射约束能量转移.md",
            "map-laser-plasma-interaction": "content/01-maps/激光等离子体相互作用导航.md",
        }
        for note_id, expected_path in expected.items():
            self.assertEqual(expected_path, paths_by_id[note_id])


if __name__ == "__main__":
    unittest.main()
