# Single-document ingestion

The ingestion commands register and normalize exactly one external document. They never scan a source directory and never copy the original PDF, JSON, image, or other source material into the repository.

## PDF input

Use the existing PDF adapter for one local PDF:

    python scripts/ingest/ingest_pdf.py ^
      --source-id <source-id> ^
      --input "<PDF_ABSOLUTE_PATH>" ^
      --citekey <citekey> ^
      --title "<verified or explicitly provisional title>" ^
      --source-type <source-type> ^
      --language <language> ^
      --logical-location "<path-independent location>"

The pypdf adapter provides page-mapped text. It does not claim verified equation, figure, or table extraction.

## MinerU JSON input

Use the MinerU JSON adapter for one existing JSON document:

    python scripts/ingest/ingest_json.py ^
      --source-id kruer-1988 ^
      --input "<JSON_ABSOLUTE_PATH>" ^
      --citekey "William Kruer-1988" ^
      --title "The Physics of Laser Plasma Reactions" ^
      --source-type textbook ^
      --language en ^
      --logical-location "external source archive / ICF-KB-SOURCES/textbooks"

The adapter requires a non-empty `pdf_info` list. It maps `page_idx + 1` to source page numbers and collects candidate span content from `para_blocks`, with `preproc_blocks` only as a fallback.

MinerU formulas, tables, images, charts, paragraph order, and spatial relationships remain unverified. The adapter reports their presence but declares equation, figure, and table capabilities false. It does not follow or copy `image_path` references.

## Records and outputs

Public, path-independent metadata is written to:

    source-index/records/<source-id>.yaml

The absolute machine-local path is written only to ignored:

    .local/source-paths.yaml

Regenerable output is confined to ignored:

    build/ingest/<source-id>/
    ├─ document.md
    ├─ document.json
    ├─ metadata.json
    ├─ extraction-log.txt
    ├─ figures/
    └─ tables/

`document.json` is a normalized page/text representation, not a copy of the input JSON. Empty `figures/` and `tables/` directories mean that no asset was promoted; they do not mean that the source contains no figures or tables.

No scientific knowledge note is created by an upload test. Selected content may enter `content/` only after comparison with the rendered original page and human review.

## Reprocessing

Reprocessing requires `--reprocess`. The command first confirms that the input SHA-256 matches the existing public record, then regenerates only ignored output. A different file cannot silently replace an existing source ID.
