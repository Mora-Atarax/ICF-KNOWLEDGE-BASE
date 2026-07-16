"""PDF extractor selection for the ingestion command."""

from .base import ExtractedPage, ExtractionResult, ExtractorCapabilities, PdfExtractor
from .pypdf_extractor import PyPdfExtractor

__all__ = [
    "ExtractedPage",
    "ExtractionResult",
    "ExtractorCapabilities",
    "PdfExtractor",
    "PyPdfExtractor",
]
