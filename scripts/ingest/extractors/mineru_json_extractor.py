"""Page-mapped candidate text adapter for MinerU JSON output."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .base import ExtractedPage, ExtractionResult, ExtractorCapabilities


def _collect_content(value: Any, output: list[str], types: set[str]) -> None:
    if isinstance(value, dict):
        block_type = str(value.get("type", ""))
        if block_type:
            types.add(block_type)
        content = value.get("content")
        if isinstance(content, str) and content.strip():
            output.append(content.strip())
        for key, child in value.items():
            if key not in {"content", "image_path"}:
                _collect_content(child, output, types)
    elif isinstance(value, list):
        for child in value:
            _collect_content(child, output, types)


class MineruJsonExtractor:
    """Read MinerU JSON without treating its output as verified knowledge."""

    name = "mineru-json"

    def version(self, document: dict[str, Any]) -> str:
        return str(document.get("_version_name") or "unknown")

    def extract(self, input_path: Path) -> ExtractionResult:
        try:
            document = json.loads(input_path.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid MinerU JSON: {exc}") from exc
        if not isinstance(document, dict):
            raise ValueError("MinerU JSON root must be an object")
        raw_pages = document.get("pdf_info")
        if not isinstance(raw_pages, list) or not raw_pages:
            raise ValueError("MinerU JSON must contain a non-empty pdf_info list")

        pages: list[ExtractedPage] = []
        observed_types: set[str] = set()
        for position, raw_page in enumerate(raw_pages, start=1):
            if not isinstance(raw_page, dict):
                raise ValueError(f"pdf_info item {position} must be an object")
            page_idx = raw_page.get("page_idx", position - 1)
            if not isinstance(page_idx, int) or page_idx < 0:
                raise ValueError(f"pdf_info item {position} has invalid page_idx")
            fragments: list[str] = []
            blocks = raw_page.get("para_blocks")
            if not isinstance(blocks, list):
                blocks = raw_page.get("preproc_blocks", [])
            _collect_content(blocks, fragments, observed_types)
            pages.append(
                ExtractedPage(
                    page_number=page_idx + 1,
                    text="\n".join(fragments),
                )
            )

        warnings = [
            "MinerU JSON is an unchecked candidate transcription; verify selected content against the rendered source page."
        ]
        if observed_types & {"inline_equation", "interline_equation"}:
            warnings.append(
                "Equation candidates are present but are not declared as verified equation extraction."
            )
        if observed_types & {"image", "image_body", "chart", "chart_body"}:
            warnings.append(
                "Image/chart references are present; no source image was copied or promoted."
            )
        if observed_types & {"table", "table_body"}:
            warnings.append(
                "Table candidates are present but are not declared as verified table extraction."
            )

        metadata = {
            key.lstrip("_"): document.get(key)
            for key in ("_backend", "_effort", "_ocr_enable", "_version_name")
            if key in document
        }
        return ExtractionResult(
            extractor=self.name,
            extractor_version=self.version(document),
            pages=pages,
            embedded_metadata=metadata,
            capabilities=ExtractorCapabilities(
                text=True,
                equations=False,
                figures=False,
                tables=False,
            ),
            warnings=warnings,
        )
