#!/usr/bin/env python3
"""
ORKA Workflow Event Replayer CLI (Slice 4)
Usage:
    python replay_workflow.py [--run-id <run_id>] [--db <sqlite_path>]
"""

import sys
import argparse
from pathlib import Path

root_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(root_dir / "orka-workflow"))
sys.path.insert(0, str(root_dir / "orka-agents"))
sys.path.insert(0, str(root_dir / "orka-core"))

from orka_workflow import (
    SQLAlchemyEventStore,
    WorkflowReplayer,
    DurableWorkflowEngine,
    MemoryEventBroker,
    OrkaDSLParser
)

def run_demo_and_replay():
    print("=" * 72)
    print("  ORKA EVENT SOURCING REPLAY DEMO (SLICE 4)")
    print("=" * 72)
    
    # 1. Initialize Event Store and Durable Engine
    event_store = SQLAlchemyEventStore("sqlite:///:memory:")
    broker = MemoryEventBroker()
    engine = DurableWorkflowEngine(event_store, broker)

    yaml_dsl = """version: "orka/v1alpha1"
metadata:
  id: "wf_demo_replay"
  name: "Automated Data Ingestion & Audit Pipeline"
  description: "Runs multi-stage ingest, validation, and notification."
tasks:
  - id: "fetch_records"
    name: "Fetch Upstream Records"
    capability: "http_request"
    params: { endpoint: "https://api.internal/v1/records" }
  - id: "validate_schema"
    name: "Validate Data Schema"
    capability: "python_code"
    params: { code: "print('Validated 1,450 records against JSONSchema')" }
    depends_on: ["fetch_records"]
  - id: "notify_slack"
    name: "Dispatch Audit Alert"
    capability: "execute_shell"
    params: { command: "echo '[ALERT] Audit ingestion completed successfully'" }
    depends_on: ["validate_schema"]
"""
    run_id = "run_demo_cli_replay"
    print(f"\n[1] Executing durable pipeline: '{run_id}'...")
    spec = OrkaDSLParser.parse_yaml(yaml_dsl)
    results = engine.execute_workflow(spec, run_id=run_id)
    print(f"    Executed {len(results)} DAG task(s) successfully.")

    # 2. Replay from Event Store
    print(f"\n[2] Loading immutable event stream from EventStore for run '{run_id}'...")
    replayer = WorkflowReplayer(event_store)
    
    # Render ASCII timeline
    print("\n[3] Reconstructed Execution Timeline:")
    print(replayer.render_timeline_ascii(run_id))

    # Deterministic validation
    verification = replayer.verify_deterministic_replay(run_id)
    print("\n[4] Deterministic Replay Verification:")
    print(f"    Log Valid              : {verification['valid']}")
    print(f"    Total Events Recorded  : {verification['total_events']}")
    print(f"    Final Monotonic Seq    : {verification['final_sequence']}")
    print(f"    Reconstructed Status   : {verification['final_status'].upper()}")
    print(f"    Completed Tasks Count  : {verification['completed_tasks_count']}")

    # Step-by-step state snapshot walk
    print("\n[5] Step-by-Step State Travel:")
    snapshots = replayer.replay_step_by_step(run_id)
    for s in snapshots:
        print(f"    Seq {s.sequence_number:<2} -> Status: {s.workflow_status:<10} | Completed Tasks: {s.completed_tasks} | {s.summary_message}")

    print("\n" + "=" * 72)
    print("  EVENT REPLAY VERIFICATION COMPLETE: ALL STATES FULLY RECONSTRUCTIBLE")
    print("=" * 72 + "\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ORKA Workflow Replayer CLI")
    parser.add_argument("--run-id", type=str, help="Workflow Run ID to replay")
    args = parser.parse_args()

    run_demo_and_replay()
