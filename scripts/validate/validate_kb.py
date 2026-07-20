"""Validate metadata, links, and repository conventions for the knowledge base."""

from __future__ import annotations

import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.kb import (
    IMAGE_SUFFIXES,
    build_note_index,
    extract_wikilinks,
    is_image_target,
    load_notes,
    metadata_links,
    resolve_link,
)


ALLOWED_TYPES = {
    "concept", "process", "equation", "model", "diagnostic", "source",
    "experiment", "simulation", "question", "idea", "bridge", "project", "map",
    "moc", "index",
}
ALLOWED_STATUSES = {"active", "draft", "reviewed", "validated", "deprecated"}
NAVIGATION_TYPES = {"moc", "index"}
ALLOWED_MATURITIES = {"seed", "developing", "stable"}
ALLOWED_GENERATORS = {"human", "codex-assisted", "imported"}
ALLOWED_SOURCE_SUBTYPES = {
    "textbook", "journal-article", "slide-deck", "report", "source-fragment",
}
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
PENDING_LOCATOR_MARKERS = ("TODO", "UNCERTAIN", "NEEDS HUMAN REVIEW")
BINARY_SOURCE_SUFFIXES = {".pdf", ".ppt", ".pptx", ".doc", ".docx"}
REQUIRED_DIRECTORIES = {
    "00_导航与索引",
    "10_基础等离子体",
    "20_激光-等离子体相互作用",
    "20_激光-等离子体相互作用/21_激光传播与吸收",
    "20_激光-等离子体相互作用/22_参量不稳定性",
    "20_激光-等离子体相互作用/23_非线性效应",
    "20_激光-等离子体相互作用/24_有质动力与粒子加速",
    "30_内爆与流体力学",
    "30_内爆与流体力学/31_火箭模型与烧蚀压",
    "30_内爆与流体力学/32_冲击波与等熵压缩",
    "30_内爆与流体力学/33_流体不稳定性",
    "30_内爆与流体力学/34_热斑形成与点火",
    "40_ICF方案与驱动器",
    "40_ICF方案与驱动器/41_直接驱动",
    "40_ICF方案与驱动器/42_间接驱动与黑腔物理",
    "40_ICF方案与驱动器/43_其他驱动",
    "50_诊断与测量",
    "60_数值模拟与代码",
    "90_模板库",
    "content/90-inbox",
}
OLD_NOTE_DIRECTORIES = {
    "content/00-system",
    "content/01-maps",
    "content/10-knowledge",
    "content/20-evidence",
    "content/30-research",
    "content/40-projects",
    "content/99-archive",
    "content/10-concepts",
    "content/20-equations",
    "content/30-models",
    "content/40-processes",
    "content/50-diagnostics",
    "content/60-evidence",
    "content/70-research",
    "content/80-projects",
}
MARKDOWN_LINK_RE = re.compile(
    r"(?P<image>!)?\[[^\]]*\]\((?P<target><[^>]+>|[^)\s]+)"
    r"(?:\s+(?:\"[^\"]*\"|'[^']*'))?\)"
)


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


def _tracked_paths(root: Path) -> set[str]:
    """Return Git-tracked paths, falling back to repository files in fixtures."""
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z"],
            check=False,
            capture_output=True,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        result = None
    if result is not None and result.returncode == 0:
        return {
            item.decode("utf-8", errors="surrogateescape").replace("\\", "/")
            for item in result.stdout.split(b"\0") if item
        }
    return {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file() and ".git" not in path.relative_to(root).parts
    }


def _clean_file_target(raw: str) -> str:
    target = raw.split("|", 1)[0].split("#", 1)[0].strip()
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1]
    return unquote(target).replace("\\", "/")


def _is_external_target(target: str) -> bool:
    lowered = target.casefold()
    return lowered.startswith(("http://", "https://", "data:", "mailto:"))


def _resolve_local_target(root: Path, note_path: Path, raw: str) -> Path:
    target = _clean_file_target(raw)
    if target.startswith("/"):
        return (root / target.lstrip("/")).resolve()
    first = target.split("/", 1)[0].casefold()
    if first in {"assets", "build", "content"}:
        return (root / target).resolve()
    return (note_path.parent / target).resolve()


def _targets_build(root: Path, note_path: Path, raw: str) -> bool:
    target = _clean_file_target(raw)
    if _is_external_target(target):
        return False
    candidate = _resolve_local_target(root, note_path, target)
    try:
        candidate.relative_to((root / "build").resolve())
    except ValueError:
        return False
    return True


def _extract_markdown_links(text: str) -> list[tuple[str, int, bool]]:
    links: list[tuple[str, int, bool]] = []
    for match in MARKDOWN_LINK_RE.finditer(text):
        line = text.count("\n", 0, match.start()) + 1
        links.append((match.group("target"), line, bool(match.group("image"))))
    return links


def validate_repository(root: Path) -> list[Issue]:
    root = root.resolve()
    issues: list[Issue] = []
    notes, parse_errors = load_notes(root)
    for path, message in parse_errors:
        issues.append(Issue(path.relative_to(root).as_posix(), "front-matter", message, 1))

    if not (root / "content").exists():
        issues.append(Issue("content", "missing-content", "content directory does not exist"))
    for directory in sorted(REQUIRED_DIRECTORIES):
        if not (root / directory).is_dir():
            issues.append(Issue(directory, "missing-directory", "required topic-based directory does not exist"))

    index = build_note_index(notes)
    seen_ids: dict[str, str] = {}
    seen_names: dict[str, str] = {}

    for note in notes:
        metadata = note.metadata
        path = note.relative_path

        for old_directory in OLD_NOTE_DIRECTORIES:
            if path == old_directory or path.startswith(f"{old_directory}/"):
                issues.append(Issue(path, "legacy-note-directory", "formal note remains in a retired type-based directory", 1))
                break

        note_type = str(metadata.get("type", ""))
        status = str(metadata.get("status", ""))
        is_navigation = note_type in NAVIGATION_TYPES
        required_fields = {"type", "status"} if is_navigation else REQUIRED_FIELDS
        required_nonempty = {"type", "status"} if is_navigation else NONEMPTY_FIELDS

        missing = sorted(required_fields - metadata.keys())
        for field in missing:
            issues.append(Issue(path, "missing-field", f"required field '{field}' is absent", 2))
        for field in sorted(required_nonempty & metadata.keys()):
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
        subtype = str(metadata.get("subtype", "")).strip()
        if note_type and note_type not in ALLOWED_TYPES:
            issues.append(Issue(path, "invalid-type", f"unsupported type '{note_type}'", note.key_lines.get("type")))
        if status and status not in ALLOWED_STATUSES:
            issues.append(Issue(path, "invalid-status", f"unsupported status '{status}'", note.key_lines.get("status")))
        elif status == "active" and note_type not in NAVIGATION_TYPES:
            issues.append(Issue(path, "invalid-status", "active status is reserved for MOC and index files", note.key_lines.get("status")))
        if note_type == "moc" and status != "active":
            issues.append(Issue(path, "invalid-moc-status", "MOC files must use status: active", note.key_lines.get("status")))
        if maturity and maturity not in ALLOWED_MATURITIES:
            issues.append(Issue(path, "invalid-maturity", f"unsupported maturity '{maturity}'", note.key_lines.get("maturity")))
        if generator and generator not in ALLOWED_GENERATORS:
            issues.append(Issue(path, "invalid-generator", f"unsupported generated-by value '{generator}'", note.key_lines.get("generated-by")))
        if subtype and note_type != "source":
            issues.append(Issue(path, "unexpected-subtype", "subtype is only supported for source notes", note.key_lines.get("subtype")))
        if note_type == "source" and subtype and subtype not in ALLOWED_SOURCE_SUBTYPES:
            issues.append(Issue(path, "invalid-subtype", f"unsupported source subtype '{subtype}'", note.key_lines.get("subtype")))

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

        citekeys_value = metadata.get("source-citekeys", [])
        locators_value = metadata.get("source-locators", [])
        citekeys = (
            {str(value).strip() for value in citekeys_value}
            if isinstance(citekeys_value, list) else set()
        )
        if isinstance(locators_value, list):
            for locator in locators_value:
                locator_text = str(locator).strip()
                if ":" not in locator_text:
                    issues.append(Issue(path, "invalid-source-locator", "source locator must use '<citekey>: <location>'", note.key_lines.get("source-locators")))
                    continue
                citekey, location = (part.strip() for part in locator_text.split(":", 1))
                if not citekey or not location:
                    issues.append(Issue(path, "invalid-source-locator", "source locator must include both citekey and location", note.key_lines.get("source-locators")))
                    continue
                if citekey not in citekeys:
                    issues.append(Issue(path, "locator-citekey-mismatch", f"locator citekey '{citekey}' is absent from source-citekeys", note.key_lines.get("source-locators")))
                if status in {"reviewed", "validated"} and any(marker in location for marker in PENDING_LOCATOR_MARKERS):
                    issues.append(Issue(path, "unresolved-source-locator", f"{status} note contains a pending source locator", note.key_lines.get("source-locators")))

        for target, line_no in extract_wikilinks(note.text):
            if not target:
                issues.append(Issue(path, "empty-link", "empty Obsidian internal link", line_no))
            elif _targets_build(root, note.path, target):
                issues.append(Issue(path, "build-link", f"formal note links to generated build content '{target}'", line_no))
            elif is_image_target(target):
                if not _resolve_local_target(root, note.path, target).is_file():
                    issues.append(Issue(path, "missing-local-image", f"cannot resolve local image '{target}'", line_no))
            elif resolve_link(target, index) is None:
                issues.append(Issue(path, "broken-link", f"cannot resolve internal link '{target}'", line_no))

        for target, line_no, is_image in _extract_markdown_links(note.text):
            clean_target = _clean_file_target(target)
            if _is_external_target(clean_target):
                continue
            if _targets_build(root, note.path, clean_target):
                issues.append(Issue(path, "build-link", f"formal note links to generated build content '{clean_target}'", line_no))
            elif is_image and Path(clean_target).suffix.casefold() in IMAGE_SUFFIXES:
                if not _resolve_local_target(root, note.path, clean_target).is_file():
                    issues.append(Issue(path, "missing-local-image", f"cannot resolve local image '{clean_target}'", line_no))

        if note_type == "source" and subtype == "source-fragment":
            targets = list(extract_wikilinks(note.body))
            metadata_targets: list[tuple[str, int]] = []
            for field in ("related", "prerequisites"):
                metadata_targets.extend((target, 0) for target in metadata_links(metadata.get(field, [])))
            linked_notes = [resolve_link(target, index) for target, _line in targets + metadata_targets]
            has_parent = any(
                linked is not None
                and linked.metadata.get("type") == "source"
                and linked.metadata.get("subtype") != "source-fragment"
                for linked in linked_notes
            )
            if not has_parent:
                issues.append(Issue(path, "source-fragment-parent", "source fragment must link to a complete source note", 1))

        for line_no, line in enumerate(note.body.splitlines(), start=note.body_start_line):
            if re.fullmatch(r"\s*#{1,6}\s*", line):
                issues.append(Issue(path, "empty-heading", "Markdown heading has no title", line_no))
            if re.search(r"\[\s*\]\(\s*\)", line):
                issues.append(Issue(path, "empty-link", "empty Markdown link", line_no))

    for tracked_path in sorted(_tracked_paths(root), key=str.casefold):
        relative = Path(tracked_path)
        if relative.suffix.casefold() in BINARY_SOURCE_SUFFIXES:
            issues.append(Issue(tracked_path, "tracked-source-binary", "original PDF/PPT/PPTX/DOC/DOCX material must remain outside the repository"))
        if relative.parts and relative.parts[0].casefold() == "build" and relative.name != ".gitkeep":
            issues.append(Issue(tracked_path, "tracked-build-file", "generated or ingestion files under build must not be tracked"))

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

