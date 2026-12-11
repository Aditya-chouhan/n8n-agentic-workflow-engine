#!/usr/bin/env python3
"""
Mock execution harness for n8n Agentic Workflow Engine.
Simulates workflow logic against sample payloads to ensure deterministic execution.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAYLOADS_DIR = ROOT / "payloads"


def test_intent_scoring():
    payload_path = PAYLOADS_DIR / "03-inbound-lead.json"
    lead = json.loads(payload_path.read_text())

    employees = lead.get("employee_count", 0)
    intent_action = lead.get("intent_action", "")
    tech_stack = lead.get("tech_stack", [])

    # 1. Firmographic
    firmo = 40 if employees >= 200 else (30 if employees >= 50 else 10)

    # 2. Behavioral
    intent = 40 if intent_action in ["demo_request", "pricing_calculator"] else 15

    # 3. Tech Stack
    target = {"salesforce", "hubspot", "snowflake", "databricks", "segment"}
    matches = len([t for t in tech_stack if t.lower() in target])
    tech = min(20, matches * 10)

    total = firmo + intent + tech
    tier = "tier_1_vip_sla" if total >= 75 else ("tier_2_sdr_queue" if total >= 50 else "tier_3_nurture")

    assert total == 100, f"Expected score 100, got {total}"
    assert tier == "tier_1_vip_sla", f"Expected VIP SLA tier, got {tier}"
    print(f"  ✅ [PASS] Inbound Intent Scoring Simulation: Score={total}/100 -> {tier}")


def test_dead_letter_classification():
    payload_path = PAYLOADS_DIR / "05-error-event.json"
    event = json.loads(payload_path.read_text())
    err_msg = event["execution"]["error"]["message"]

    is_transient = "ETIMEDOUT" in err_msg or "429" in err_msg
    category = "TRANSIENT_NETWORK_TIMEOUT" if "ETIMEDOUT" in err_msg else "UNKNOWN"
    action = "SCHEDULED_BACKOFF_REPLAY" if is_transient else "HUMAN_ALERT"

    assert is_transient is True
    assert category == "TRANSIENT_NETWORK_TIMEOUT"
    assert action == "SCHEDULED_BACKOFF_REPLAY"
    print(f"  ✅ [PASS] Dead-Letter Classification Simulation: Category={category} -> Action={action}")


def main():
    print("=" * 60)
    print(" n8n Agentic Workflow Engine — Offline Execution Simulation")
    print("=" * 60)
    test_intent_scoring()
    test_dead_letter_classification()
    print("-" * 60)
    print("All simulation test gates passed.")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())
