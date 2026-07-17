"""Register and normalize exactly one external MinerU JSON document."""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.ingest.extractors import MineruJsonExtractor
from scripts.ingest.ingest_pdf import build_output_directory, _write_build_outputs
from scripts.ingest.source_registry import (
    DuplicateSourceError,
    calculate_sha256,
    load_source_record,
    public_record_path,
    register_source,
    write_local_source_path,
)


def _new_public_record(
    args: argparse.Namespace,
    input_path: Path,
    sha256: str,
    result: Any,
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
        "input_format": "mineru-json",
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
        "--logical-location", default="external source archive"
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
            f"Input MinerU JSON does not exist: {input_path}",
            file=sys.stderr,
        )
        return 2
    if input_path.suffix.casefold() != ".json":
        print(f"Input must be a JSON file: {input_path}", file=sys.stderr)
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

        result = MineruJsonExtractor().extract(input_path)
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
        print(f"MinerU JSON ingestion failed: {exc}", file=sys.stderr)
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
