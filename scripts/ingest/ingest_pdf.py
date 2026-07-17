"""Ingest exactly one local PDF into a traceable build directory."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.ingest.extractors import ExtractionResult, PyPdfExtractor
from scripts.ingest.source_registry import (
    DuplicateSourceError,
    calculate_sha256,
    load_source_record,
    public_record_path,
    register_source,
    write_local_source_path,
)


def build_output_directory(root: Path, source_id: str) -> Path:
    """Return the only permitted location for regenerable ingest output."""

    output = (root / "build" / "ingest" / source_id).resolve()
    build_root = (root / "build").resolve()
    try:
        output.relative_to(build_root)
    except ValueError as exc:
        raise ValueError("ingest output must remain under build/") from exc
    return output


def _document_markdown(
    source_id: str, result: ExtractionResult
) -> str:
    lines = [
        f"# Extracted document: {source_id}",
        "",
        "> Regenerable candidate text extraction. Page numbers follow the adapter source-page mapping.",
        "> Verify selected text, equations, figures, and tables against the rendered source page.",
        "",
    ]
    for page in result.pages:
        lines.extend(
            [
                f"## Source p. {page.page_number}",
                "",
                f"<!-- source-locator: p. {page.page_number} -->",
                "",
                page.text
                or "NEEDS HUMAN REVIEW: No extractable text on this page.",
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


def _document_json(
    source_id: str, result: ExtractionResult
) -> dict[str, Any]:
    return {
        "source_id": source_id,
        "extractor": result.extractor,
        "extractor_version": result.extractor_version,
        "pages": [
            {
                "page_number": page.page_number,
                "source_locator": f"p. {page.page_number}",
                "text": page.text,
            }
            for page in result.pages
        ],
    }


def _write_build_outputs(
    output: Path,
    source_id: str,
    input_path: Path,
    sha256: str,
    result: ExtractionResult,
) -> None:
    output.mkdir(parents=True, exist_ok=True)
    (output / "figures").mkdir(exist_ok=True)
    (output / "tables").mkdir(exist_ok=True)
    (output / "document.md").write_text(
        _document_markdown(source_id, result), encoding="utf-8"
    )
    (output / "document.json").write_text(
        json.dumps(
            _document_json(source_id, result),
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    metadata = {
        "source_id": source_id,
        "input_path": str(input_path.resolve()),
        "original_filename": input_path.name,
        "sha256": sha256,
        "size_bytes": input_path.stat().st_size,
        "page_count": len(result.pages),
        "embedded_metadata": result.embedded_metadata,
        "extractor": result.extractor,
        "extractor_version": result.extractor_version,
        "capabilities": vars(result.capabilities),
    }
    (output / "metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    log_lines = [
        f"source_id={source_id}",
        f"input_path={input_path.resolve()}",
        f"extractor={result.extractor}",
        f"extractor_version={result.extractor_version}",
        f"page_count={len(result.pages)}",
        f"text_extraction={result.capabilities.text}",
        f"equation_extraction={result.capabilities.equations}",
        f"figure_extraction={result.capabilities.figures}",
        f"table_extraction={result.capabilities.tables}",
    ]
    log_lines.extend(
        f"warning={warning}" for warning in result.warnings
    )
    if not result.capabilities.equations:
        log_lines.append(
            "NEEDS HUMAN REVIEW: Equation extraction is uncertain."
        )
    (output / "extraction-log.txt").write_text(
        "\n".join(log_lines) + "\n", encoding="utf-8"
    )


def _new_public_record(
    args: argparse.Namespace,
    input_path: Path,
    sha256: str,
    result: ExtractionResult,
) -> dict[str, Any]:
    today = date.today().isoformat()
    return {
        "source_id": args.source_id,
        "citekey": args.citekey,
        "title": args.title,
        "source_type": args.source_type,
        "authors": [],
        "year": "unknown",
        "journal": "unknown",
        "doi": "unknown",
        "language": args.language,
        "original_filename": input_path.name,
        "sha256": sha256,
        "size_bytes": input_path.stat().st_size,
        "page_count": len(result.pages),
        "copyright_status": "unknown",
        "ingest_status": "pilot",
        "extractor": result.extractor,
        "extractor_version": result.extractor_version,
        "registered": today,
        "last_processed": today,
        "recommended_source_directory_id": args.source_id,
        "logical_location": args.logical_location,
    }


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-id", required=True)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--citekey", default="unknown")
    parser.add_argument("--title", default="unknown")
    parser.add_argument("--source-type", default="unknown")
    parser.add_argument("--language", default="unknown")
    parser.add_argument(
        "--logical-location", default="local source archive"
    )
    parser.add_argument(
        "--reprocess",
        action="store_true",
        help=(
            "regenerate build output for an existing source after "
            "verifying its hash"
        ),
    )
    return parser


def run(
    argv: list[str] | None = None, root: Path | None = None
) -> int:
    args = create_parser().parse_args(argv)
    root = (root or Path(__file__).resolve().parents[2]).resolve()
    input_path = args.input.expanduser().resolve()
    if not input_path.is_file():
        print(
            f"Input PDF does not exist: {input_path}",
            file=sys.stderr,
        )
        return 2
    if input_path.suffix.casefold() != ".pdf":
        print(f"Input must be a PDF: {input_path}", file=sys.stderr)
        return 2

    try:
        sha256 = calculate_sha256(input_path)
        record_path = public_record_path(root, args.source_id)
        if record_path.exists():
            if not args.reprocess:
                raise DuplicateSourceError(
                    f"source_id already registered: {args.source_id}"
                )
            existing = load_source_record(record_path)
            if existing.get("sha256") != sha256:
                raise ValueError(
                    "existing source_id has a different SHA-256"
                )

        extractor = PyPdfExtractor()
        result = extractor.extract(input_path)
        if not record_path.exists():
            register_source(
                root,
                _new_public_record(
                    args, input_path, sha256, result
                ),
            )
        write_local_source_path(root, args.source_id, input_path)
        output = build_output_directory(root, args.source_id)
        _write_build_outputs(
            output,
            args.source_id,
            input_path,
            sha256,
            result,
        )
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"PDF ingestion failed: {exc}", file=sys.stderr)
        return 1

    print(
        "Registered source: "
        f"{record_path.relative_to(root).as_posix()}"
    )
    print(
        "Generated ingest output: "
        f"{output.relative_to(root).as_posix()}"
    )
    print(
        f"Extractor: {result.extractor} "
        f"{result.extractor_version}"
    )
    print(f"Pages: {len(result.pages)}")
    return 0


def main() -> int:
    return run()


if __name__ == "__main__":
    raise SystemExit(main())
