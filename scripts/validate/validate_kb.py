"""Validate metadata, links, and repository conventions for the knowledge base."""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.kb import build_note_index, extract_wikilinks, load_notes, resolve_link


ALLOWED_TYPES = {
    "concept", "process", "equation", "model", "diagnostic", "source",
    "experiment", "simulation", "question", "idea", "bridge", "project", "map",
}
ALLOWED_STATUSES = {"draft", "reviewed", "validated", "deprecated"}
ALLOWED_MATURITIES = {"seed", "developing", "stable"}
ALLOWED_GENERATORS = {"human", "codex-assisted", "imported"}
REQUIRED_FIELDS = {
    "id", "title", "type", "status", "maturity", "domains", "aliases", "related",
    "prerequisites", "source-citekeys", "source-locators", "generated-by", "created",
    "last-reviewed",
}
NONEMPTY_FIELDS = {"id", "title", "type", "status", "maturity", "generated-by", "created"}
LIST_FIELDS = {
    "domains", "aliases", "related", "prerequisites", "source-citekeys", "source-locators",
}
SOURCE_REQUIRED_TYPES = {
    "concept", "process", "equation", "model", "diagnostic", "source", "experiment",
    "simulation", "bridge",
}
FORBIDDEN_VALIDATED_MARKERS = ("TODO", "UNCERTAIN", "HYPOTHESIS", "NEEDS HUMAN REVIEW")
KNOWN_BUILD_FILES = {".gitkeep", "knowledge-graph.json", "orphan-notes.md", "broken-links.md"}


@dataclass(frozen=True)
class Issue:
    path: str
    code: str
    message: str
    line: int | None = None

    def format(self) -> str:
        location = f"{self.path}:{self.line}" if self.line else self.path
        return f"{location}: [{self.code}] {self.message}"


def _is_empty(value: object) -> bool:
    return value == "" or value == [] or value is None


def validate_repository(root: Path) -> list[Issue]:
    root = root.resolve()
    issues: list[Issue] = []
    notes, parse_errors = load_notes(root)
    for path, message in parse_errors:
        issues.append(Issue(path.relative_to(root).as_posix(), "front-matter", message, 1))

    if not (root / "content").exists():
        issues.append(Issue("content", "missing-content", "content directory does not exist"))

    index = build_note_index(notes)
    seen_ids: dict[str, str] = {}
    seen_names: dict[str, str] = {}

    for note in notes:
        metadata = note.metadata
        path = note.relative_path

        missing = sorted(REQUIRED_FIELDS - metadata.keys())
        for field in missing:
            issues.append(Issue(path, "missing-field", f"required field '{field}' is absent", 2))
        for field in sorted(NONEMPTY_FIELDS & metadata.keys()):
            if _is_empty(metadata[field]):
                issues.append(Issue(path, "empty-field", f"required field '{field}' is empty", note.key_lines[field]))
        for field in sorted(LIST_FIELDS & metadata.keys()):
            if not isinstance(metadata[field], list):
                issues.append(Issue(path, "field-type", f"field '{field}' must be a YAML list", note.key_lines[field]))

        note_id = str(metadata.get("id", "")).strip()
        if note_id:
            folded_id = note_id.casefold()
            if folded_id in seen_ids:
                issues.append(Issue(path, "duplicate-id", f"id '{note_id}' also appears in {seen_ids[folded_id]}", note.key_lines.get("id")))
            else:
                seen_ids[folded_id] = path

        filename_key = note.path.name.casefold()
        if filename_key in seen_names:
            issues.append(Issue(path, "duplicate-filename", f"filename conflicts with {seen_names[filename_key]}", 1))
        else:
            seen_names[filename_key] = path

        note_type = str(metadata.get("type", ""))
        status = str(metadata.get("status", ""))
        maturity = str(metadata.get("maturity", ""))
        generator = str(metadata.get("generated-by", ""))
        if note_type and note_type not in ALLOWED_TYPES:
            issues.append(Issue(path, "invalid-type", f"unsupported type '{note_type}'", note.key_lines.get("type")))
        if status and status not in ALLOWED_STATUSES:
            issues.append(Issue(path, "invalid-status", f"unsupported status '{status}'", note.key_lines.get("status")))
        if maturity and maturity not in ALLOWED_MATURITIES:
            issues.append(Issue(path, "invalid-maturity", f"unsupported maturity '{maturity}'", note.key_lines.get("maturity")))
        if generator and generator not in ALLOWED_GENERATORS:
            issues.append(Issue(path, "invalid-generator", f"unsupported generated-by value '{generator}'", note.key_lines.get("generated-by")))

        created = str(metadata.get("created", ""))
        if created and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", created):
            issues.append(Issue(path, "invalid-date", "created must use YYYY-MM-DD", note.key_lines.get("created")))

        if status in {"reviewed", "validated"} and note_type in SOURCE_REQUIRED_TYPES:
            for field in ("source-citekeys", "source-locators"):
                if _is_empty(metadata.get(field)):
                    issues.append(Issue(path, "missing-source", f"{status} {note_type} note requires non-empty {field}", note.key_lines.get(field)))
        if status == "validated":
            for marker in FORBIDDEN_VALIDATED_MARKERS:
                for line_no, line in enumerate(note.body.splitlines(), start=note.body_start_line):
                    if marker in line:
                        issues.append(Issue(path, "validated-marker", f"validated note still contains '{marker}'", line_no))
        if generator == "codex-assisted" and status in {"reviewed", "validated"}:
            issues.append(Issue(path, "codex-status", "Codex-assisted note may only remain draft or deprecated", note.key_lines.get("status")))
        if note_type in {"idea", "question"} and status == "validated":
            issues.append(Issue(path, "research-status", f"{note_type} note cannot be validated", note.key_lines.get("status")))

        for target, line_no in extract_wikilinks(note.text):
            if not target:
                issues.append(Issue(path, "empty-link", "empty Obsidian internal link", line_no))
            elif resolve_link(target, index) is None:
                issues.append(Issue(path, "broken-link", f"cannot resolve internal link '{target}'", line_no))

        for line_no, line in enumerate(note.body.splitlines(), start=note.body_start_line):
            if re.fullmatch(r"\s*#{1,6}\s*", line):
                issues.append(Issue(path, "empty-heading", "Markdown heading has no title", line_no))
            if re.search(r"\[\s*\]\(\s*\)", line):
                issues.append(Issue(path, "empty-link", "empty Markdown link", line_no))

    build_dir = root / "build"
    if build_dir.exists():
        for path in build_dir.rglob("*"):
            relative = path.relative_to(build_dir)
            if relative.parts and relative.parts[0] == "ingest":
                continue
            if path.is_file() and path.name not in KNOWN_BUILD_FILES:
                issues.append(Issue(path.relative_to(root).as_posix(), "unexpected-build-file", "unexpected file in generated build directory"))

    return sorted(issues, key=lambda issue: (issue.path.casefold(), issue.line or 0, issue.code))


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    root = Path(argv[0]) if argv else Path(__file__).resolve().parents[2]
    issues = validate_repository(root)
    if issues:
        print(f"Knowledge-base validation failed with {len(issues)} issue(s):")
        for issue in issues:
            print(issue.format())
        return 1
    note_count = len(load_notes(root.resolve())[0])
    print(f"Knowledge-base validation passed: {note_count} Markdown note(s) checked.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

