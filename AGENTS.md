# Codex collaboration rules

## Scope and preservation

- Never delete, overwrite, or modify original source files.
- Do not commit large source binaries such as PDF, PPT, PPTX, DOC, or DOCX files to this repository.
- Keep each task focused on one explicit goal. Do not refactor unrelated code.
- Do not change names, directory structure, dependency versions, or global configuration unless the task explicitly requires it.
- Record optional optimizations as suggestions; do not implement them without approval.

## Scientific content

- Scientific notes newly created or substantially rewritten by Codex must use `generated-by: codex-assisted` and `status: draft`.
- Codex must never promote a note to `reviewed` or `validated`.
- Do not add formulas, numerical values, thresholds, experimental conclusions, or applicability claims without an explicit source.
- Mark uncertain material with `TODO:`, `UNCERTAIN:`, `HYPOTHESIS:`, or `NEEDS HUMAN REVIEW:`.
- Never invent page numbers, equation numbers, figure numbers, DOIs, authors, titles, or experimental parameters.
- Preserve precise `source-locators` in source-backed notes.
- Separate speculation from established facts in `question`, `idea`, and `bridge` notes.
- `bridge` is optional and must not be generated in bulk during initialization.

## Repository consistency

- When changing metadata rules, templates, or knowledge structure, update related documentation and tests together.
- Generated files may only be written under `build/`.
- Do not manually edit generated files under `build/`.
- Run the validator, graph builder, and full unit-test suite after changes, and report actual results.

