# Ingestion policy

## Status of extraction output

MinerU output is an intermediate candidate transcription, not formal knowledge and not a verified representation of a source. Complete extracted Markdown must never be moved directly into a formal knowledge module.

The controlled workflow is:

```text
original PDF/PPTX outside the repository
→ MinerU candidate transcription
→ rendered page or slide images
→ select only content needed by the knowledge base
→ compare selections with the original rendered page or slide
→ create or update one canonical knowledge note in the appropriate module
→ update the relevant MOC files
```

Only selected locations require human checking. Do not claim page-by-page review of unused material.

## Intermediate directory

All raw extraction output belongs under:

```text
build/ingest/<source-id>/
├─ raw.md
├─ raw.json
├─ rendered-pages/
├─ extracted-images/
└─ extraction-log.txt
```

These files are ignored build artifacts and must not be committed. Unselected parsed images remain here.

## Verification rules

1. Do not treat MinerU Markdown paragraph order as the true reading order of a slide.
2. Do not use complete MinerU Markdown as a formal content note.
3. Check recognized formulas against the original rendered page before adding them to a knowledge note.
4. Determine relationships among formulas, figures, arrows, labels, and text from the original rendered page or slide.
5. Check only locations selected for formal use.
6. Never create deterministic scientific conclusions from unchecked extraction output.
7. Never automatically copy all source figures into `assets/`.
8. Never automatically split a document into page or slide source fragments.

## Promotion into the knowledge base

Before selected content enters a formal knowledge module:

- identify or create the one complete source note for the document;
- confirm the citekey and locator;
- compare the selected content with the rendered original;
- update the canonical topic note instead of creating a source-specific duplicate;
- place the note in one primary physical-domain directory;
- add it to every relevant MOC without copying the file;
- record extraction limitations and unresolved uncertainty;
- place only deliberately retained images in `assets/`, with source, locator, and role recorded near the embed.

Original PDF/PPTX files remain outside the repository. `source-index/` stores only their text metadata and controlled-location records.
