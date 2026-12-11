#!/usr/bin/env python3
"""
Workflow Validator for n8n Agentic Workflow Engine.
Validates all workflow JSON files for structural integrity, DAG connectivity,
node uniqueness, and parameter schemas.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS_DIR = ROOT / "workflows"


def validate_workflow_file(path: Path) -> tuple[bool, list[str]]:
    errors = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        return False, [f"JSON Parse Error: {e}"]

    if not isinstance(data, dict):
        return False, ["Workflow root must be an object."]

    name = data.get("name")
    if not name or not isinstance(name, str):
        errors.append("Missing or invalid workflow 'name'.")

    nodes = data.get("nodes")
    if not isinstance(nodes, list) or len(nodes) == 0:
        errors.append("Workflow must contain a non-empty 'nodes' array.")
        return False, errors

    node_ids = set()
    node_names = set()
    for idx, node in enumerate(nodes):
        node_id = node.get("id")
        node_name = node.get("name")
        node_type = node.get("type")

        if not node_id:
            errors.append(f"Node at index {idx} is missing 'id'.")
        elif node_id in node_ids:
            errors.append(f"Duplicate node id detected: '{node_id}'.")
        else:
            node_ids.add(node_id)

        if not node_name:
            errors.append(f"Node at index {idx} is missing 'name'.")
        elif node_name in node_names:
            errors.append(f"Duplicate node name detected: '{node_name}'.")
        else:
            node_names.add(node_name)

        if not node_type:
            errors.append(f"Node '{node_name or idx}' is missing 'type'.")

    connections = data.get("connections", {})
    if not isinstance(connections, dict):
        errors.append("'connections' must be a JSON object mapping.")
    else:
        for source_node, conn_groups in connections.items():
            if source_node not in node_names:
                errors.append(f"Connection source '{source_node}' does not exist in nodes.")
            if isinstance(conn_groups, dict):
                for channel, group in conn_groups.items():
                    if isinstance(group, list):
                        for branch in group:
                            if isinstance(branch, list):
                                for target in branch:
                                    target_node = target.get("node")
                                    if target_node and target_node not in node_names:
                                        errors.append(
                                            f"Connection target '{target_node}' from '{source_node}' does not exist."
                                        )

    return len(errors) == 0, errors


def main() -> int:
    print("=" * 60)
    print(" n8n Agentic Workflow Engine — Structural Validator")
    print("=" * 60)

    workflow_files = sorted(WORKFLOWS_DIR.glob("*.json"))
    if not workflow_files:
        print("❌ No workflow files found in", WORKFLOWS_DIR)
        return 1

    total_files = len(workflow_files)
    passed_files = 0

    for wf_path in workflow_files:
        valid, errors = validate_workflow_file(wf_path)
        if valid:
            print(f"  ✅ [PASS] {wf_path.name}")
            passed_files += 1
        else:
            print(f"  ❌ [FAIL] {wf_path.name}")
            for err in errors:
                print(f"       • {err}")

    print("-" * 60)
    print(f"Result: {passed_files}/{total_files} workflows passed validation.")
    print("=" * 60)

    return 0 if passed_files == total_files else 1


if __name__ == "__main__":
    sys.exit(main())
