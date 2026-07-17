"""Interfaces shared by document extraction adapters."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol


@dataclass(frozen=True)
class ExtractorCapabilities:
    """Explicitly declares what an extractor can and cannot recover."""

    text: bool
    equations: bool
    figures: bool
    tables: bool


@dataclass(frozen=True)
class ExtractedPage:
    """Candidate text associated with one source page."""

    page_number: int
    text: str


@dataclass
class ExtractionResult:
    """Normalized result returned by every extraction adapter."""

    extractor: str
    extractor_version: str
    pages: list[ExtractedPage]
    embedded_metadata: dict[str, Any]
    capabilities: ExtractorCapabilities
    warnings: list[str] = field(default_factory=list)


class PdfExtractor(Protocol):
    """Protocol implemented by a concrete, independently callable adapter."""

    name: str

    def version(self) -> str:
        """Return the actual installed extractor version."""

    def extract(self, input_path: Path) -> ExtractionResult:
        """Extract a PDF without modifying it."""
