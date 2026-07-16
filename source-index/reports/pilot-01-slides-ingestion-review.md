# pilot-01-slides ingestion review

Review date: 2026-07-15

## Source identification

- Source ID: pilot-01-slides
- Citekey: concept
- Original filename: clh-LPI讲座-上-20260624(1).pdf
- Source type confirmed from content: presentation-slides
- File size: 2,428,096 bytes
- Physical PDF pages: 21
- SHA-256: a2de2281dec69430478030fc90bf17a1bdc2d9619b089fe8d89b4230d202a4f1
- Copyright status: unknown
- Public record: source-index/records/pilot-01-slides.yaml
- Logical location: local source archive / ICF-KB-SOURCES

The original PDF was read in place. It was not copied, moved, modified, added to Git, or uploaded to an online service.

## Extraction tool and version

Environment detection:

| Tool | Detected version/status | Role |
| --- | --- | --- |
| pypdf | 6.10.0 | Primary adapter for page-mapped text and embedded metadata |
| pdfplumber | 0.11.9 | Detected but not used; avoiding a second parsing framework |
| Poppler pdfinfo | 26.05.0 | Page-count comparison and environment check |
| Poppler pdftoppm | 26.05.0 | Visual QA rendering only |
| TeX Live pdftotext | detected and usable | Comparison extraction only; not the adapter |
| System Python | 3.9.12; no pypdf/pdfplumber | Validation/tests |
| Codex bundled Python | includes pypdf 6.10.0 | Actual pilot ingestion runtime |

Primary command:

    <bundled-python> scripts/ingest/ingest_pdf.py --source-id pilot-01-slides --input "<PDF_ABSOLUTE_PATH>" --citekey concept --title "LPI讲座（上）" --source-type presentation-slides --language zh-CN --logical-location "local source archive / ICF-KB-SOURCES"

The adapter explicitly declares equation, figure, and table extraction unsupported.

## Text extraction quality

Rating: usable-with-review

- Chinese body text and main headings are generally recoverable.
- Page-order mapping is stable across all 21 physical pages.
- Multi-column p. 1 is linearized and reading order requires review.
- Superscripts, subscripts, special symbols and some list markers degrade in plain text.
- Pages dominated by graphics (especially pp. 17–20) cannot be understood from text extraction alone.

## Equation extraction quality

Rating: poor

- No equation-aware parser was used.
- Plain-text extraction loses or ambiguously orders fractions, roots, vectors, superscripts and subscripts.
- Visual review found scientifically relevant equations on pp. 3, 7–9, 11, 13, 15–16.
- The p. 8 and p. 9 relations are readable enough to seed draft notes, but still require human verification.
- p. 16 line-/circular-polarization relations and table must not be reconstructed from extracted text.

NEEDS HUMAN REVIEW: Equation extraction is uncertain.

## Figure extraction quality

Rating: poor

- No figure extractor was used and no figure image is claimed as extracted.
- Visual review shows substantial scientific diagrams on pp. 17–21.
- The document does not expose reliable original figure numbers for those page graphics.
- No images were copied to assets/ because long-term need, original source, numbering, and copyright are unresolved.

## Table extraction quality

Rating: not-tested

- No table extractor was used.
- p. 16 contains a visible numeric table, but no structured table output was generated.
- Any future transcription must be manually checked against the rendered page.

## Page mapping quality

Rating: good

- pypdf reports 21 physical pages.
- Poppler independently reports 21 pages.
- Physical PDF p. 1 displays slide footer 2; physical p. 21 displays footer 22.
- The footer offset is consistently +1 in the reviewed sample.
- All persistent source locators use physical PDF pages.

NEEDS HUMAN REVIEW: Confirm the offset on every page before promoting any note beyond draft.

## Metadata conflicts

Rating: usable-with-review

- The PDF contains no embedded metadata.
- No identifiable title page is present in the 21-page file.
- The title “LPI讲座（上）” is filename-derived, not embedded metadata.
- “clh” and “20260624” occur only in the filename and were not interpreted as author initials or publication date.
- The requested example schema suggested journal-article, but the content is visibly presentation slides; the public record therefore uses presentation-slides.
- Poppler pdfinfo displayed a zero-byte size while also reading 21 pages and emitted nameToUnicode lookup warnings under the non-ASCII user path. The authoritative size comes from the operating-system file stat and is confirmed by Python.
- Authors, year, journal, and DOI remain unknown.

## Created source note

- content/60-evidence/sources/LPI讲座上-pilot-01.md

## Created candidate notes

All four candidates are status: draft, maturity: seed, generated-by: codex-assisted.

1. content/10-concepts/德拜长度与静电屏蔽.md — p. 8
2. content/20-equations/电子等离子体振荡频率.md — p. 9
3. content/10-concepts/ICF等离子体参数范围（讲座报告值）.md — p. 21
4. content/70-research/questions/LPI改变能量沉积模式的条件.md — pp. 2, 4

No bridge note was created.

## Items requiring human correction

### Bibliographic identity

- Confirm the actual presentation title.
- Identify author(s), organization, presentation date, and version.
- Determine whether an external bibliographic record or primary source exists.

### Formulae

- p. 3: momentum/Lorentz-force notation, vector symbols and unit system.
- p. 7: Saha equation exponent, prefactor, units and assumptions.
- p. 8: Debye-length unit system, numerical coefficient, example conversion, and λ_D/λ_De notation.
- p. 9: plasma-frequency unit system, square root in the numerical approximation, and response-time interpretation.
- p. 11: all three eigenmode dispersion relations.
- p. 13: coupling parameter, inter-particle spacing and regime boundaries.
- p. 15: laser-intensity definition and parameter symbols.
- p. 16: LP/CP normalization, powers, polarization factor, table values, and the quiver-energy statement.

### Figures and tables

- pp. 17–21: identify original sources, captions, figure numbers, scientific labels, and copyright.
- p. 16: manually transcribe the table only if a durable knowledge note needs it.
- p. 19: verify the isothermal free-expansion model diagram and equations visually.

### Pages and scientific content

- Verify physical-page/footer-number offset across all 21 pages.
- Check whether pp. 5–6 are intentional duplicate outline slides.
- Confirm that ICF ranges on p. 21 have the intended spatial/temporal region and drive context.
- Do not treat lecture summaries or reported ranges as validated universal claims.
- Cross-check all candidate content against explicit primary or reviewed sources.

## Recommended next action

Rating: usable-with-review

Have a domain expert review the source note side by side with the original PDF, starting with pp. 8, 9, 16, 19, and 21. Correct bibliographic identity and formula/unit details first. Only then decide whether any candidate should be expanded or whether a small number of licensed, cropped scientific figures are needed. Keep every note draft until that review is complete.
