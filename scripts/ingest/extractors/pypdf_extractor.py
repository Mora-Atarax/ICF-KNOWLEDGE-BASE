"""Text-only PDF adapter backed by pypdf."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .base import ExtractedPage, ExtractionResult, ExtractorCapabilities


class PyPdfExtractor:
    """Recover page-mapped text and embedded metadata with pypdf.

    This adapter deliberately does not claim equation, figure, or table
    extraction. Those capabilities remain false even when glyphs happen to be
    present in the extracted text.
    """

    name = "pypdf"

    def _module(self):
        try:
            import pypdf
        except ImportError as exc:
            raise RuntimeError(
                "pypdf is required for PDF ingestion; install requirements.txt "
                "or run with the bundled Codex Python runtime"
            ) from exc
        return pypdf

    def version(self) -> str:
        return str(self._module().__version__)

    def extract(self, input_path: Path) -> ExtractionResult:
        pypdf = self._module()
        reader = pypdf.PdfReader(str(input_path))
        pages: list[ExtractedPage] = []
        warnings: list[str] = []
        for page_number, page in enumerate(reader.pages, start=1):
            try:
                text = page.extract_text() or ""
            except Exception as exc:
                text = ""
                warnings.append(f"p. {page_number}: text extraction failed: {exc}")
            if not text.strip():
                warnings.append(f"p. {page_number}: no extractable text")
            pages.append(ExtractedPage(page_number=page_number, text=text.strip()))

        raw_metadata = dict(reader.metadata or {})
        metadata: dict[str, Any] = {
            str(key).lstrip("/"): value
            for key, value in raw_metadata.items()
            if isinstance(value, (str, int, float, bool)) or value is None
        }
        return ExtractionResult(
            extractor=self.name,
            extractor_version=self.version(),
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
