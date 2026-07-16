from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

from scripts.graph.build_graph import build_graph
from scripts.ingest.extractors import (
    ExtractedPage,
    ExtractionResult,
    ExtractorCapabilities,
)
from scripts.ingest.ingest_pdf import (
    _write_build_outputs,
    build_output_directory,
    run,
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
from scripts.kb import parse_front_matter
from scripts.validate.validate_kb import validate_repository


ROOT = Path(__file__).resolve().parents[1]
CANDIDATE_PATHS = (
    "content/10-concepts/德拜长度与静电屏蔽.md",
    "content/20-equations/电子等离子体振荡频率.md",
    "content/10-concepts/ICF等离子体参数范围（讲座报告值）.md",
    "content/70-research/questions/LPI改变能量沉积模式的条件.md",
)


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
            content = b"single-pdf-pilot"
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
    def test_missing_input_returns_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = run(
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


class PilotRepositoryTests(unittest.TestCase):
    def test_public_record_has_no_absolute_path(self) -> None:
        path = (
            ROOT
            / "source-index"
            / "records"
            / "pilot-01-slides.yaml"
        )
        record = load_source_record(path)
        rendered = render_source_record(record)
        self.assertNotIn(str(ROOT), rendered)
        self.assertNotIn(":\\", rendered)

    def test_candidate_notes_remain_draft(self) -> None:
        for relative in CANDIDATE_PATHS:
            note = parse_front_matter(ROOT / relative, ROOT)
            self.assertEqual("draft", note.metadata["status"])
            self.assertEqual("seed", note.metadata["maturity"])
            self.assertEqual(
                "codex-assisted",
                note.metadata["generated-by"],
            )
            self.assertEqual(
                ["concept"], note.metadata["source-citekeys"]
            )
            self.assertTrue(note.metadata["source-locators"])

    def test_new_internal_links_are_valid(self) -> None:
        issues = validate_repository(ROOT)
        broken = [issue for issue in issues if issue.code == "broken-link"]
        self.assertEqual([], broken)

    def test_graph_includes_pilot_notes(self) -> None:
        graph = build_graph(ROOT)
        node_ids = {node["id"] for node in graph["nodes"]}
        self.assertIn("source-pilot-01-slides", node_ids)
        self.assertIn(
            "concept-debye-length-screening", node_ids
        )
        self.assertIn(
            "equation-electron-plasma-frequency", node_ids
        )


if __name__ == "__main__":
    unittest.main()
