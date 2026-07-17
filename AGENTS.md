# Codex collaboration rules

## Scope and preservation

- Never delete, overwrite, or modify original source files.
- Do not commit large source binaries such as PDF, PPT, PPTX, DOC, or DOCX files to this repository.
- Keep each task focused on one explicit goal. Do not refactor unrelated code.
- Do not change names, directory structure, dependency versions, or global configuration unless the task explicitly requires it.
- Record optional optimizations as suggestions; do not implement them without approval.
- Do not automatically move, copy, or commit original source material.
- Structural migrations must use `git mv` and preserve every stable note `id`.

## Knowledge organization

- Organize canonical knowledge notes by physical topic; use YAML `type` for the note's primary function.
- Do not create source-specific duplicates of the same knowledge object. Multiple sources should support one canonical knowledge note.
- Do not mechanically split a note because formulas, figures, derivations, or physical explanations use different forms.
- Do not automatically merge notes whose semantic equivalence has not been confirmed by a human.
- Default to one source note per source document.
- Do not create page or slide fragments in bulk. A `source-fragment` is optional, must be justified by page complexity, and must link to its complete source note.

## Scientific content

- Scientific notes newly created or substantially rewritten by Codex must use `generated-by: codex-assisted` and `status: draft`.
- Codex must never promote a note to `reviewed` or `validated`.
- Do not add formulas, numerical values, thresholds, experimental conclusions, or applicability claims without an explicit source.
- Mark uncertain material with `TODO:`, `UNCERTAIN:`, `HYPOTHESIS:`, or `NEEDS HUMAN REVIEW:`.
- Never invent page numbers, equation numbers, figure numbers, DOIs, authors, titles, or experimental parameters.
- Preserve precise `source-locators` in source-backed notes. Each locator must begin with a citekey present in `source-citekeys`.
- Separate speculation from established facts in `question`, `idea`, and `bridge` notes.
- `bridge` is optional and must not be generated in bulk during initialization.

## Ingestion safety

- Treat MinerU output as an intermediate candidate transcription, never as formal knowledge.
- Do not create deterministic scientific conclusions directly from unchecked MinerU output.
- Compare selected formulas, figures, text order, and spatial relationships against the original rendered page or slide before using them.
- Write all raw extraction output under `build/ingest/<source-id>/`; never move complete MinerU Markdown into `content/`.
- Review only locations actually selected for the knowledge base; do not imply that an unselected document was checked page by page.

## Repository consistency

- When changing metadata rules, templates, or knowledge structure, update related documentation and tests together.
- Generated files may only be written under `build/`.
- Do not manually edit or commit generated files under `build/`.
- Keep `.obsidian/` at the repository root and preserve `assets`, `templates`, and `content/90-inbox` settings.
- Run the validator, graph builder, and full unit-test suite after changes, and report actual results.

