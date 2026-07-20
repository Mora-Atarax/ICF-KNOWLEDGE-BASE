"""Shared parsing helpers for the Markdown knowledge base.

The repository intentionally uses a small YAML subset in front matter so the
validation and graph tools can run with only the Python standard library.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


WIKILINK_RE = re.compile(r"\[\[([^\[\]]*?)\]\]")
IMAGE_SUFFIXES = {
    ".avif", ".bmp", ".gif", ".jpeg", ".jpg", ".png", ".svg", ".tif",
    ".tiff", ".webp",
}
KNOWLEDGE_ROOTS = (
    "00_导航与索引",
    "10_基础等离子体",
    "20_激光-等离子体相互作用",
    "30_内爆与流体力学",
    "40_ICF方案与驱动器",
    "50_诊断与测量",
    "60_数值模拟与代码",
    "content",
)


@dataclass
class Note:
    path: Path
    relative_path: str
    metadata: dict[str, Any]
    body: str
    text: str
    key_lines: dict[str, int]
    body_start_line: int


class FrontMatterError(ValueError):
    """Raised when a note has absent or unsupported front matter."""


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
        return value[1:-1]
    return value


def _parse_inline_list(value: str) -> list[str]:
    inner = value[1:-1].strip()
    if not inner:
        return []
    try:
        row = next(csv.reader([inner], skipinitialspace=True))
    except csv.Error as exc:
        raise FrontMatterError(f"invalid inline list: {value}") from exc
    return [_unquote(item) for item in row]


def _parse_value(value: str) -> Any:
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        return _parse_inline_list(value)
    if not value:
        return ""
    return _unquote(value)


def parse_front_matter(path: Path, root: Path) -> Note:
    text = path.read_text(encoding="utf-8-sig")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise FrontMatterError("missing opening YAML delimiter")

    try:
        closing_index = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration as exc:
        raise FrontMatterError("missing closing YAML delimiter") from exc

    metadata: dict[str, Any] = {}
    key_lines: dict[str, int] = {}
    current_list_key: str | None = None

    for index in range(1, closing_index):
        raw = lines[index]
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if raw[:1].isspace() and stripped.startswith("-"):
            if current_list_key is None:
                raise FrontMatterError(f"line {index + 1}: list item has no parent key")
            existing = metadata[current_list_key]
            if existing == "":
                existing = []
                metadata[current_list_key] = existing
            if not isinstance(existing, list):
                raise FrontMatterError(f"line {index + 1}: mixed scalar and list values")
            existing.append(_unquote(stripped[1:].strip()))
            continue
        if ":" not in raw:
            raise FrontMatterError(f"line {index + 1}: expected 'key: value'")
        key, value = raw.split(":", 1)
        key = key.strip()
        if not key or key in metadata:
            detail = "empty key" if not key else f"duplicate key '{key}'"
            raise FrontMatterError(f"line {index + 1}: {detail}")
        metadata[key] = _parse_value(value)
        key_lines[key] = index + 1
        current_list_key = key

    body_lines = lines[closing_index + 1 :]
    return Note(
        path=path,
        relative_path=path.relative_to(root).as_posix(),
        metadata=metadata,
        body="\n".join(body_lines),
        text=text,
        key_lines=key_lines,
        body_start_line=closing_index + 2,
    )


def discover_markdown(root: Path) -> list[Path]:
    paths: set[Path] = set()
    for directory in KNOWLEDGE_ROOTS:
        note_root = root / directory
        if note_root.exists():
            paths.update(note_root.rglob("*.md"))
    return sorted(paths, key=lambda path: path.as_posix().casefold())


def load_notes(root: Path) -> tuple[list[Note], list[tuple[Path, str]]]:
    notes: list[Note] = []
    errors: list[tuple[Path, str]] = []
    for path in discover_markdown(root):
        try:
            notes.append(parse_front_matter(path, root))
        except (OSError, UnicodeError, FrontMatterError) as exc:
            errors.append((path, str(exc)))
    return notes, errors


def normalize_link_target(raw: str) -> str:
    target = raw.split("|", 1)[0].split("#", 1)[0].strip().replace("\\", "/")
    if target.lower().endswith(".md"):
        target = target[:-3]
    return target


def is_image_target(target: str) -> bool:
    """Return whether a wikilink target names a supported local image."""
    clean = target.split("|", 1)[0].split("#", 1)[0].strip().replace("\\", "/")
    return Path(clean).suffix.casefold() in IMAGE_SUFFIXES


def extract_wikilinks(text: str) -> Iterable[tuple[str, int]]:
    for match in WIKILINK_RE.finditer(text):
        line = text.count("\n", 0, match.start()) + 1
        yield normalize_link_target(match.group(1)), line


def build_note_index(notes: Iterable[Note]) -> dict[str, list[Note]]:
    index: dict[str, list[Note]] = {}
    for note in notes:
        rel = Path(note.relative_path)
        candidates = {
            note.path.stem,
            str(note.metadata.get("title", "")),
            rel.with_suffix("").as_posix(),
        }
        if rel.parts and rel.parts[0] == "content":
            candidates.add(Path(*rel.parts[1:]).with_suffix("").as_posix())
        for candidate in candidates:
            key = candidate.strip().replace("\\", "/").casefold()
            if key:
                index.setdefault(key, []).append(note)
    return index


def resolve_link(target: str, index: dict[str, list[Note]]) -> Note | None:
    matches = index.get(target.replace("\\", "/").casefold(), [])
    return matches[0] if len(matches) == 1 else None


def metadata_links(value: Any) -> Iterable[str]:
    values = value if isinstance(value, list) else [value]
    for item in values:
        if not isinstance(item, str):
            continue
        found = False
        for target, _line in extract_wikilinks(item):
            found = True
            yield target
        if not found and item.strip():
            yield normalize_link_target(item)

