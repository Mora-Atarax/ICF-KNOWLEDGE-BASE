# Topic-based knowledge organization

## Core rule

`content/10-knowledge/` uses physical topics as directories. YAML `type` records the primary function of each note. Validators and graph tools must not infer type from a directory name.

A canonical knowledge note may combine equations, figures, physical interpretation, derivation, applicability, experimental signatures, and source discussion. Separate notes are justified by independent maintenance, citation, verification, or reuse—not by presentation form alone.

## Canonical notes and multiple sources

One physical knowledge object should have one primary note. Textbooks, slide decks, papers, reports, experiments, and simulations may contribute complementary representations to the same note.

Use an Evidence map:

| Source | Location | Contribution | Form |
|---|---|---|---|
| `[[source note]]` | verified locator or explicit TODO | definition, derivation, figure, application, or validation | text, equation, diagram, or data |

Do not silently resolve differences between sources. Record the difference in the knowledge note and create a `question` note when investigation is required.

## Source locators

Each locator uses `<citekey>: <location>`, and the citekey must occur in `source-citekeys`. Draft notes may use a pending marker after a real citekey, such as `ExampleKey: TODO: confirm exact page`. Reviewed and validated notes may not contain pending locators.

Only locations actually used by the knowledge base require precise checking. There is no requirement to create or validate a note for every page or slide.

## Source notes and fragments

A source document normally has one complete `type: source` note with an optional subtype:

- `textbook`
- `journal-article`
- `slide-deck`
- `report`
- `source-fragment`

Complete source notes document bibliographic information, document scope, relevant topics and locations, claims or representations actually used, extraction limits, linked knowledge notes, and human review status. They are not general full-document summaries.

A source fragment is optional. Create one only when an important page or slide contains semantic relationships that automated extraction cannot preserve. Every fragment must link to a complete source note. Do not generate fragments page-by-page or slide-by-slide.

## Figures and diagrams

Figures that explain an equation, model, process, or concept belong in the canonical knowledge note. A figure does not become a separate knowledge object merely because its asset path differs from the note path.

Use:

- `assets/figures/sources/<source-id>/` for selected source figures retained long term.
- `assets/diagrams/<topic>/` for original or redrawn diagrams.

Near each embedded figure, record the source note, original page or slide locator, and the figure's role in the current note. Do not copy every figure from a source. Unselected extracted images remain under `build/ingest/` and are not committed.

