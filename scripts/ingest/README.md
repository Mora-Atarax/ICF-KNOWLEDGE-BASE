# Single-PDF ingestion

This workflow registers and extracts exactly one local PDF. It never scans a
source directory and never copies the original document into the repository.

## Parser detection for pilot 01

- Primary text parser: pypdf 6.10.0
- Visual QA renderer: Poppler pdftoppm 26.05.0
- Also detected: TeX Live pdftotext; it was used only as a comparison during
  the pilot and is not part of the reproducible adapter.
- Equation extraction: unsupported
- Figure extraction: unsupported
- Table extraction: unsupported

Install the pinned Python dependency when it is not already available:

    python -m pip install -r requirements.txt

The Codex bundled runtime used for this pilot already contains the dependency.

## First registration

    python scripts/ingest/ingest_pdf.py ^
      --source-id pilot-01-slides ^
      --input "<PDF_ABSOLUTE_PATH>" ^
      --citekey concept ^
      --title "LPI讲座（上）" ^
      --source-type presentation-slides ^
      --language zh-CN ^
      --logical-location "local source archive / ICF-KB-SOURCES"

PowerShell users can place the command on one line or replace the caret line
continuations with backticks. If the default Python does not expose the pinned
package, replace it with the configured bundled Python executable.

The public record intentionally omits the absolute path. The machine-local path
is written to ignored .local/source-paths.yaml.

## Reprocessing

Reprocessing requires an explicit flag. The command verifies that the current
PDF hash matches the registered hash before regenerating output:

    python scripts/ingest/ingest_pdf.py ^
      --source-id pilot-01-slides ^
      --input "<PDF_ABSOLUTE_PATH>" ^
      --reprocess

All regenerable files are confined to build/ingest/<SOURCE_ID>/. Empty figures/
and tables/ directories indicate unsupported extraction rather than a claim
that the document contains none. The extraction log always marks equations for
human review.
