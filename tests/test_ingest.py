from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scripts.graph.build_graph import build_graph
from scripts.ingest.extractors import (
    ExtractedPage,
    ExtractionResult,
    ExtractorCapabilities,
    MineruJsonExtractor,
)
from scripts.ingest.ingest_json import run as run_json
from scripts.ingest.ingest_pdf import (
    _write_build_outputs,
    build_output_directory,
    run as run_pdf,
)
from scripts.ingest.source_registry import (
    DuplicateSourceError,
    PUBLIC_REQUIRED_FIELDS,
    SourceRegistryError,
    calculate_sha256,
    load_source_record,
    register_source,
    render_source_record,
)
from scripts.validate.validate_kb import validate_repository


ROOT = Path(__file__).resolve().parents[1]

def sample_record(**overrides: object) -> dict[str, object]:
    record: dict[str, object] = {
        "source_id": "sample-source",
        "citekey": "sample",
        "title": "Sample",
        "source_type": "presentation-slides",
        "authors": [],
        "year": "unknown",
        "journal": "unknown",
        "doi": "unknown",
        "language": "unknown",
        "original_filename": "sample.pdf",
        "sha256": "0" * 64,
        "size_bytes": 1,
        "page_count": 1,
        "copyright_status": "unknown",
        "ingest_status": "pilot",
        "extractor": "test",
        "extractor_version": "1.0",
        "registered": "2026-07-15",
        "last_processed": "2026-07-15",
        "recommended_source_directory_id": "sample-source",
        "logical_location": "local source archive",
    }
    record.update(overrides)
    return record


def write_mineru_fixture(path: Path) -> None:
    document = {
        "pdf_info": [
            {
                "page_idx": 0,
                "para_blocks": [
                    {
                        "type": "title",
                        "lines": [
                            {
                                "spans": [
                                    {"type": "text", "content": "Fixture title"}
                                ]
                            }
                        ],
                    },
                    {
                        "type": "text",
                        "lines": [
                            {
                                "spans": [
                                    {"type": "text", "content": "Body text"},
                                    {
                                        "type": "inline_equation",
                                        "content": "x+y",
                                    },
                                ]
                            }
                        ],
                    },
                ],
            },
            {
                "page_idx": 1,
                "para_blocks": [
                    {
                        "type": "image",
                        "blocks": [
                            {
                                "type": "image_caption",
                                "lines": [
                                    {
                                        "spans": [
                                            {
                                                "type": "text",
                                                "content": "Figure caption",
                                            }
                                        ]
                                    }
                                ],
                            }
                        ],
                        "image_path": "images/example.png",
                    }
                ],
            },
        ],
        "_backend": "hybrid",
        "_effort": "medium",
        "_ocr_enable": True,
        "_version_name": "3.4.0",
    }
    path.write_text(
        json.dumps(document, ensure_ascii=False),
        encoding="utf-8",
    )


class SourceRegistryTests(unittest.TestCase):
    def test_source_record_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "record.yaml"
            record = sample_record()
            path.write_text(
                render_source_record(record), encoding="utf-8"
            )
            loaded = load_source_record(path)
            self.assertEqual(record, loaded)
            self.assertTrue(
                PUBLIC_REQUIRED_FIELDS.issubset(loaded)
            )

    def test_sha256_calculation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "source.pdf"
            content = b"single-document-pilot"
            path.write_bytes(content)
            self.assertEqual(
                hashlib.sha256(content).hexdigest(),
                calculate_sha256(path),
            )

    def test_duplicate_source_id_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            register_source(root, sample_record())
            with self.assertRaises(DuplicateSourceError):
                register_source(root, sample_record())

    def test_absolute_path_is_rejected_from_public_record(
        self,
    ) -> None:
        record = sample_record(
            logical_location=(
                "E:\\Users\\someone\\private\\sample.pdf"
            )
        )
        with self.assertRaises(SourceRegistryError):
            render_source_record(record)


class IngestCommandTests(unittest.TestCase):
    def test_missing_pdf_input_returns_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = run_pdf(
                [
                    "--source-id",
                    "missing-source",
                    "--input",
                    str(root / "missing.pdf"),
                ],
                root=root,
            )
            self.assertNotEqual(0, result)

    def test_output_directory_cannot_escape_build(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = build_output_directory(
                root, "sample-source"
            )
            self.assertEqual(
                (root / "build" / "ingest" / "sample-source").resolve(),
                output,
            )
            with self.assertRaises(ValueError):
                build_output_directory(root, "../../outside")

    def test_intermediate_outputs_are_only_under_build(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            input_path = root / "input.pdf"
            input_path.write_bytes(b"fixture")
            output = build_output_directory(root, "sample-source")
            result = ExtractionResult(
                extractor="fixture",
                extractor_version="1.0",
                pages=[ExtractedPage(1, "Fixture text")],
                embedded_metadata={},
                capabilities=ExtractorCapabilities(
                    text=True,
                    equations=False,
                    figures=False,
                    tables=False,
                ),
            )
            _write_build_outputs(
                output,
                "sample-source",
                input_path,
                calculate_sha256(input_path),
                result,
            )
            build_root = (root / "build").resolve()
            for path in root.rglob("*"):
                if path.is_file() and path != input_path:
                    path.resolve().relative_to(build_root)

    def test_validator_allows_ingest_build_tree(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "content").mkdir()
            generated = (
                root
                / "build"
                / "ingest"
                / "sample-source"
                / "metadata.json"
            )
            generated.parent.mkdir(parents=True)
            generated.write_text("{}\n", encoding="utf-8")
            self.assertEqual([], validate_repository(root))


class MineruJsonTests(unittest.TestCase):
    def test_extractor_normalizes_pages_and_marks_candidates(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.json"
            write_mineru_fixture(path)

            result = MineruJsonExtractor().extract(path)

            self.assertEqual("mineru-json", result.extractor)
            self.assertEqual("3.4.0", result.extractor_version)
            self.assertEqual(2, len(result.pages))
            self.assertEqual(
                "Fixture title\nBody text\nx+y",
                result.pages[0].text,
            )
            self.assertEqual("Figure caption", result.pages[1].text)
            self.assertFalse(result.capabilities.equations)
            self.assertFalse(result.capabilities.figures)
            self.assertFalse(result.capabilities.tables)
            self.assertGreaterEqual(len(result.warnings), 2)

    def test_json_command_registers_without_copying_source(self) -> None:
        with tempfile.TemporaryDirectory() as source_directory:
            with tempfile.TemporaryDirectory() as repository_directory:
                source = Path(source_directory) / "fixture.json"
                root = Path(repository_directory)
                write_mineru_fixture(source)

                result = run_json(
                    [
                        "--source-id",
                        "fixture-mineru",
                        "--input",
                        str(source),
                        "--citekey",
                        "Fixture",
                        "--title",
                        "Fixture MinerU extraction",
                        "--source-type",
                        "textbook",
                    ],
                    root=root,
                )

                self.assertEqual(0, result)
                record_path = (
                    root
                    / "source-index"
                    / "records"
                    / "fixture-mineru.yaml"
                )
                record = load_source_record(record_path)
                self.assertEqual("mineru-json", record["extractor"])
                self.assertEqual("3.4.0", record["extractor_version"])
                self.assertEqual(2, record["page_count"])
                self.assertEqual("mineru-json", record["input_format"])
                self.assertNotIn(str(source), record_path.read_text(encoding="utf-8"))
                self.assertTrue(
                    (
                        root
                        / "build"
                        / "ingest"
                        / "fixture-mineru"
                        / "document.md"
                    ).is_file()
                )
                self.assertFalse((root / source.name).exists())

    def test_invalid_json_returns_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "invalid.json"
            source.write_text("{", encoding="utf-8")
            result = run_json(
                [
                    "--source-id",
                    "invalid-json",
                    "--input",
                    str(source),
                ],
                root=root,
            )
            self.assertNotEqual(0, result)


class KruerRepositoryTests(unittest.TestCase):
    def test_public_record_has_expected_upload_metadata(self) -> None:
        path = (
            ROOT
            / "source-index"
            / "records"
            / "kruer-1988.yaml"
        )
        record = load_source_record(path)
        rendered = render_source_record(record)
        self.assertEqual(
            "William Kruer-1988", record["citekey"]
        )
        self.assertEqual(
            ["William Kruer"], record["authors"]
        )
        self.assertEqual(1988, record["year"])
        self.assertEqual(
            "Kruer-1988-The Physics of laser plasma reactions.json",
            record["original_filename"],
        )
        self.assertEqual(
            "user-confirmed-no-copyright-shareable",
            record["copyright_status"],
        )
        self.assertEqual(
            "complete-textbook-user-confirmed",
            record["completeness"],
        )
        self.assertEqual("mineru-json", record["extractor"])
        self.assertEqual("3.4.0", record["extractor_version"])
        self.assertEqual(192, record["page_count"])
        self.assertNotIn(str(ROOT), rendered)
        self.assertNotIn(":\\", rendered)


    def test_internal_links_are_valid(self) -> None:
        issues = validate_repository(ROOT)
        broken = [issue for issue in issues if issue.code == "broken-link"]
        self.assertEqual([], broken)

    def test_upload_does_not_create_scientific_notes(self) -> None:
        graph = build_graph(ROOT)
        node_ids = {node["id"] for node in graph["nodes"]}
        self.assertFalse(
            any("kruer" in node_id.casefold() for node_id in node_ids)
        )


if __name__ == "__main__":
    unittest.main()
