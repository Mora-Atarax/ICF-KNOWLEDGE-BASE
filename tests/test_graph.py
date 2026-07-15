from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.graph.build_graph import build_graph
from tests.test_validate import write_note


class GraphTests(unittest.TestCase):
    def test_graph_builder_writes_valid_json(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(root, "Alpha", body="# Definition\n\nSee [[Beta]].")
            write_note(root, "Beta")

            graph = build_graph(root)
            output = root / "build" / "knowledge-graph.json"
            loaded = json.loads(output.read_text(encoding="utf-8"))

            self.assertEqual(2, len(graph["nodes"]))
            self.assertEqual(1, len(graph["edges"]))
            self.assertEqual(graph, loaded)
            self.assertTrue((root / "build" / "orphan-notes.md").exists())
            self.assertTrue((root / "build" / "broken-links.md").exists())


if __name__ == "__main__":
    unittest.main()

