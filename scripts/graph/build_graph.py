"""Export a typed JSON graph and Markdown health reports from the vault."""

from __future__ import annotations

import json
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.kb import (
    Note,
    build_note_index,
    extract_wikilinks,
    is_image_target,
    load_notes,
    metadata_links,
    resolve_link,
)


RELATION_FIELDS = ("related", "prerequisites", "measures", "describes", "implemented-in", "used-in")


def graph_note_id(note: Note) -> str:
    note_id = str(note.metadata.get("id", "")).strip()
    if note_id:
        return note_id
    return f"path:{Path(note.relative_path).with_suffix('').as_posix()}"


def graph_note_title(note: Note) -> str:
    return str(note.metadata.get("title", "")).strip() or note.path.stem


def build_graph(root: Path) -> dict[str, list[dict[str, str]]]:
    root = root.resolve()
    notes, parse_errors = load_notes(root)
    if parse_errors:
        details = "; ".join(f"{path}: {message}" for path, message in parse_errors)
        raise ValueError(f"cannot build graph with invalid notes: {details}")

    index = build_note_index(notes)
    nodes: list[dict[str, str]] = []
    edges: list[dict[str, str]] = []
    broken: list[tuple[str, str, str]] = []
    edge_keys: set[tuple[str, str, str]] = set()

    for note in notes:
        note_id = graph_note_id(note)
        nodes.append({
            "id": note_id,
            "title": graph_note_title(note),
            "type": str(note.metadata.get("type", "")),
            "status": str(note.metadata.get("status", "")),
            "path": note.relative_path,
        })

    for note in notes:
        source_id = graph_note_id(note)
        relations: list[tuple[str, str]] = []
        for field in RELATION_FIELDS:
            for target in metadata_links(note.metadata.get(field, [])):
                relations.append((target, field))
        for target, _line in extract_wikilinks(note.body):
            if not is_image_target(target):
                relations.append((target, "wikilink"))

        for target, relation in relations:
            resolved = resolve_link(target, index)
            if resolved is None:
                broken.append((note.relative_path, target, relation))
                continue
            target_id = graph_note_id(resolved)
            key = (source_id, target_id, relation)
            if key not in edge_keys:
                edge_keys.add(key)
                edges.append({"source": source_id, "target": target_id, "relation": relation})

    nodes.sort(key=lambda node: node["id"].casefold())
    edges.sort(key=lambda edge: (edge["source"].casefold(), edge["target"].casefold(), edge["relation"]))
    graph = {"nodes": nodes, "edges": edges}

    build_dir = root / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    (build_dir / "knowledge-graph.json").write_text(
        json.dumps(graph, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    connected = {edge["source"] for edge in edges} | {edge["target"] for edge in edges}
    orphan_lines = ["# Orphan notes", ""]
    orphans = [node for node in nodes if node["id"] not in connected]
    if orphans:
        orphan_lines.extend(f"- `{node['id']}` — {node['title']} (`{node['path']}`)" for node in orphans)
    else:
        orphan_lines.append("No orphan notes found.")
    (build_dir / "orphan-notes.md").write_text("\n".join(orphan_lines) + "\n", encoding="utf-8")

    broken_lines = ["# Broken links", ""]
    if broken:
        broken_lines.extend(
            f"- `{path}` → `{target}` (relation: `{relation}`)"
            for path, target, relation in sorted(broken)
        )
    else:
        broken_lines.append("No broken links found.")
    (build_dir / "broken-links.md").write_text("\n".join(broken_lines) + "\n", encoding="utf-8")
    return graph


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    root = Path(argv[0]) if argv else Path(__file__).resolve().parents[2]
    try:
        graph = build_graph(root)
    except (OSError, ValueError) as exc:
        print(f"Knowledge-graph build failed: {exc}", file=sys.stderr)
        return 1
    print(f"Knowledge graph generated: {len(graph['nodes'])} node(s), {len(graph['edges'])} edge(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

