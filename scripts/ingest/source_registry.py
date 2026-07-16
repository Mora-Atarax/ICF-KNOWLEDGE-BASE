"""Public source-record and local-path registry helpers."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any, Mapping


SOURCE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
PUBLIC_REQUIRED_FIELDS = {
    "source_id",
    "citekey",
    "title",
    "source_type",
    "authors",
    "year",
    "journal",
    "doi",
    "language",
    "original_filename",
    "sha256",
    "size_bytes",
    "page_count",
    "copyright_status",
    "ingest_status",
    "extractor",
    "extractor_version",
    "registered",
    "last_processed",
}


class SourceRegistryError(ValueError):
    """Raised when a source record is unsafe or inconsistent."""


class DuplicateSourceError(SourceRegistryError):
    """Raised when an existing source_id would be overwritten."""


def calculate_sha256(path: Path, chunk_size: int = 1024 * 1024) -> str:
    """Return the lowercase SHA-256 digest for a file."""

    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _parse_value(raw: str) -> Any:
    raw = raw.strip()
    if not raw:
        return ""
    if raw in {"unknown", "null"}:
        return raw
    if raw.startswith(('"', "[")) or re.fullmatch(r"-?\d+", raw):
        try:
            return json.loads(raw)
        except json.JSONDecodeError as exc:
            raise SourceRegistryError(f"unsupported YAML value: {raw}") from exc
    return raw


def load_source_record(path: Path) -> dict[str, Any]:
    """Parse the intentionally small YAML subset used by public records."""

    record: dict[str, Any] = {}
    for line_number, raw_line in enumerate(
        path.read_text(encoding="utf-8-sig").splitlines(), start=1
    ):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in raw_line:
            raise SourceRegistryError(f"line {line_number}: expected key: value")
        key, raw_value = raw_line.split(":", 1)
        key = key.strip()
        if not key or key in record:
            raise SourceRegistryError(f"line {line_number}: empty or duplicate key")
        record[key] = _parse_value(raw_value)
    return record


def _format_value(value: Any) -> str:
    if isinstance(value, (list, str)):
        if value == "unknown":
            return "unknown"
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    raise SourceRegistryError(f"unsupported public record value: {value!r}")


def render_source_record(record: Mapping[str, Any]) -> str:
    """Render deterministic YAML without machine-specific absolute paths."""

    missing = sorted(PUBLIC_REQUIRED_FIELDS - record.keys())
    if missing:
        raise SourceRegistryError(
            f"missing public source fields: {', '.join(missing)}"
        )
    source_id = str(record["source_id"])
    if not SOURCE_ID_RE.fullmatch(source_id):
        raise SourceRegistryError(f"invalid source_id: {source_id}")
    lines: list[str] = []
    for key, value in record.items():
        rendered = _format_value(value)
        if isinstance(value, str) and Path(value).is_absolute():
            raise SourceRegistryError(
                f"absolute path is forbidden in public field '{key}'"
            )
        lines.append(f"{key}: {rendered}")
    output = "\n".join(lines) + "\n"
    if re.search(r"(?:[A-Za-z]:[\\/]|^/)", output, re.MULTILINE):
        raise SourceRegistryError(
            "absolute local path is forbidden in public source records"
        )
    return output


def public_record_path(root: Path, source_id: str) -> Path:
    if not SOURCE_ID_RE.fullmatch(source_id):
        raise SourceRegistryError(f"invalid source_id: {source_id}")
    return root / "source-index" / "records" / f"{source_id}.yaml"


def register_source(root: Path, record: Mapping[str, Any]) -> Path:
    """Create one new public record, refusing duplicate source identifiers."""

    path = public_record_path(root, str(record.get("source_id", "")))
    if path.exists():
        raise DuplicateSourceError(
            f"source_id already registered: {record.get('source_id', '')}"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_source_record(record), encoding="utf-8")
    return path


def write_local_source_path(
    root: Path, source_id: str, input_path: Path
) -> Path:
    """Store the absolute machine path only in the ignored local registry."""

    local_file = root / ".local" / "source-paths.yaml"
    local_file.parent.mkdir(parents=True, exist_ok=True)
    entries: dict[str, str] = {}
    if local_file.exists():
        for raw_line in local_file.read_text(
            encoding="utf-8-sig"
        ).splitlines():
            if not raw_line.strip() or raw_line.lstrip().startswith("#"):
                continue
            key, raw_value = raw_line.split(":", 1)
            entries[key.strip()] = json.loads(raw_value.strip())
    entries[source_id] = str(input_path.resolve())
    content = "# Machine-local paths; this file is ignored by Git.\n"
    content += "\n".join(
        f"{key}: {json.dumps(value, ensure_ascii=False)}"
        for key, value in sorted(entries.items())
    )
    local_file.write_text(content + "\n", encoding="utf-8")
    return local_file
