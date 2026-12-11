"""
Unit tests for n8n Agentic Workflow Engine.
Verifies workflow JSON structures, connections, node schemas, and payload integrity.
"""

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS_DIR = ROOT / "workflows"
PAYLOADS_DIR = ROOT / "payloads"
OUTPUT_DIR = ROOT / "output"


class TestWorkflowEngine(unittest.TestCase):
    def setUp(self):
        self.workflow_files = sorted(WORKFLOWS_DIR.glob("*.json"))
        self.payload_files = sorted(PAYLOADS_DIR.glob("*.json"))
        self.output_files = sorted(OUTPUT_DIR.glob("*.json"))

    def test_workflow_count(self):
        """Ensure all 5 production workflows exist."""
        self.assertEqual(len(self.workflow_files), 5, "Expected exactly 5 production workflows.")

    def test_all_workflows_valid_json(self):
        """Verify each workflow parses as valid JSON with required root keys."""
        for path in self.workflow_files:
            with self.subTest(file=path.name):
                content = json.loads(path.read_text(encoding="utf-8"))
                self.assertIsInstance(content, dict)
                self.assertIn("name", content)
                self.assertIn("nodes", content)
                self.assertIn("connections", content)
                self.assertGreater(len(content["nodes"]), 0)

    def test_node_uniqueness_and_properties(self):
        """Verify node IDs and names are unique and contain necessary type information."""
        for path in self.workflow_files:
            with self.subTest(file=path.name):
                data = json.loads(path.read_text(encoding="utf-8"))
                node_ids = set()
                node_names = set()
                for node in data["nodes"]:
                    self.assertIn("id", node)
                    self.assertIn("name", node)
                    self.assertIn("type", node)
                    self.assertNotIn(node["id"], node_ids, f"Duplicate id: {node['id']}")
                    self.assertNotIn(node["name"], node_names, f"Duplicate name: {node['name']}")
                    node_ids.add(node["id"])
                    node_names.add(node["name"])

    def test_connections_validity(self):
        """Verify all connection targets reference existing nodes in the workflow."""
        for path in self.workflow_files:
            with self.subTest(file=path.name):
                data = json.loads(path.read_text(encoding="utf-8"))
                node_names = {n["name"] for n in data["nodes"]}
                connections = data.get("connections", {})
                for src, conn_types in connections.items():
                    self.assertIn(src, node_names, f"Connection source '{src}' not in nodes")
                    for c_type, groups in conn_types.items():
                        for branch in groups:
                            for target in branch:
                                target_node = target.get("node")
                                self.assertIn(target_node, node_names, f"Target '{target_node}' not in nodes")

    def test_payloads_exist_and_valid(self):
        """Verify test payloads exist and parse as valid JSON."""
        self.assertGreater(len(self.payload_files), 0, "Expected at least one test payload.")
        for p in self.payload_files:
            with self.subTest(payload=p.name):
                data = json.loads(p.read_text(encoding="utf-8"))
                self.assertIsInstance(data, dict)

    def test_execution_proofs_exist(self):
        """Verify output execution proofs exist and contain execution records."""
        self.assertGreater(len(self.output_files), 0, "Expected at least one execution proof.")
        for out in self.output_files:
            with self.subTest(proof=out.name):
                data = json.loads(out.read_text(encoding="utf-8"))
                self.assertIn("workflow_name", data)


if __name__ == "__main__":
    unittest.main()
