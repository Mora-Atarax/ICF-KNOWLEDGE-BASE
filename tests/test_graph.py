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

    def test_node_type_comes_from_yaml_not_topic_path(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            topic = "content/10-knowledge/laser-plasma-interaction/sbs"
            write_note(root, "Concept node", directory=topic, type="concept")
            write_note(root, "Equation node", directory=topic, type="equation")

            graph = build_graph(root)
            nodes = {node["id"]: node for node in graph["nodes"]}

            self.assertEqual("concept", nodes["concept-node"]["type"])
            self.assertEqual("equation", nodes["equation-node"]["type"])
            self.assertIn("/sbs/", nodes["equation-node"]["path"])

    def test_embedded_image_is_not_a_graph_edge(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_note(root, "Illustrated", body="# Figure\n\n![[assets/diagrams/sbs/example.png]]")

            graph = build_graph(root)
            report = (root / "build" / "broken-links.md").read_text(encoding="utf-8")

            self.assertEqual([], graph["edges"])
            self.assertIn("No broken links found.", report)


if __name__ == "__main__":
    unittest.main()
