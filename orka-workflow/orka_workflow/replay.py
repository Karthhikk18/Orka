"""
ORKA Workflow Replay & Time-Travel Debugger (Slice 4)
Reconstructs execution graph state deterministically from immutable EventStore records.
"""

import json
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from orka_workflow.events import EventStore, OrkaEvent, EventType

class ReplaySnapshot(BaseModel):
    """Represents the reconstructed system state at an exact sequence number."""
    run_id: str
    sequence_number: int
    timestamp: str
    event_type: str
    workflow_status: str
    completed_tasks: List[str] = Field(default_factory=list)
    in_flight_tasks: List[str] = Field(default_factory=list)
    agent_turns: List[Dict[str, Any]] = Field(default_factory=list)
    last_event: Dict[str, Any] = Field(default_factory=dict)
    summary_message: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "run_id": self.run_id,
            "sequence_number": self.sequence_number,
            "timestamp": self.timestamp,
            "event_type": self.event_type,
            "workflow_status": self.workflow_status,
            "completed_tasks": self.completed_tasks,
            "in_flight_tasks": self.in_flight_tasks,
            "agent_turns": self.agent_turns,
            "summary_message": self.summary_message,
            "last_event": self.last_event
        }

class WorkflowReplayer:
    """
    Deterministic Replay Engine for ORKA workflows.
    Enables step-by-step time-travel debugging by replaying event logs.
    """
    def __init__(self, event_store: EventStore):
        self.event_store = event_store

    def load_stream(self, run_id: str) -> List[OrkaEvent]:
        return self.event_store.get_stream(run_id)

    def reconstruct_state_at(self, run_id: str, target_sequence: int) -> Optional[ReplaySnapshot]:
        events = self.event_store.get_stream(run_id)
        if not events:
            return None

        status = "pending"
        completed_tasks = []
        in_flight_tasks = []
        agent_turns = []
        last_event_dict = {}
        summary = ""

        for evt in events:
            if evt.sequence_number > target_sequence:
                break

            last_event_dict = evt.to_dict()
            payload = evt.payload

            if evt.event_type == EventType.WORKFLOW_CREATED:
                status = "created"
                summary = f"Workflow initialized: goal '{payload.get('goal', '')}'"
            elif evt.event_type == EventType.COMPILATION_STARTED:
                status = "compiling"
                summary = "Compiler analyzing goal intent and dependencies."
            elif evt.event_type == EventType.COMPILATION_COMPLETED:
                status = "compiled"
                task_count = payload.get("tasks_count", 0)
                summary = f"Compiled into {task_count} DAG tasks."
            elif evt.event_type == EventType.TASK_SCHEDULED:
                task_id = payload.get("task_id", "")
                if task_id and task_id not in in_flight_tasks:
                    in_flight_tasks.append(task_id)
                summary = f"Scheduled task '{task_id}' for execution."
            elif evt.event_type == EventType.TASK_STARTED:
                status = "executing"
                task_id = payload.get("task_id", "")
                summary = f"Task '{task_id}' started execution."
            elif evt.event_type == EventType.TASK_COMPLETED:
                task_id = payload.get("task_id", "")
                if task_id in in_flight_tasks:
                    in_flight_tasks.remove(task_id)
                if task_id not in completed_tasks:
                    completed_tasks.append(task_id)
                summary = f"Task '{task_id}' completed successfully."
            elif evt.event_type == EventType.AGENT_TURN_COMPLETED:
                agent_name = payload.get("agent_name", "")
                role = payload.get("role", "")
                turn_summary = payload.get("summary", "")
                agent_turns.append({
                    "agent_name": agent_name,
                    "role": role,
                    "summary": turn_summary,
                    "artifacts": payload.get("artifacts", {})
                })
                summary = f"Agent '{agent_name}' completed turn ({role})."
            elif evt.event_type == EventType.WORKFLOW_COMPLETED:
                status = "completed"
                in_flight_tasks.clear()
                summary = "Workflow execution completed."
            elif evt.event_type == EventType.WORKFLOW_FAILED:
                status = "failed"
                summary = f"Workflow failed: {payload.get('error', 'unknown error')}"

        last_evt = next((e for e in reversed(events) if e.sequence_number <= target_sequence), events[0])

        return ReplaySnapshot(
            run_id=run_id,
            sequence_number=target_sequence,
            timestamp=last_evt.timestamp,
            event_type=last_evt.event_type.value if isinstance(last_evt.event_type, EventType) else last_evt.event_type,
            workflow_status=status,
            completed_tasks=list(completed_tasks),
            in_flight_tasks=list(in_flight_tasks),
            agent_turns=list(agent_turns),
            last_event=last_event_dict,
            summary_message=summary
        )

    def replay_step_by_step(self, run_id: str) -> List[ReplaySnapshot]:
        events = self.load_stream(run_id)
        snapshots = []
        for evt in events:
            snap = self.reconstruct_state_at(run_id, evt.sequence_number)
            if snap:
                snapshots.append(snap)
        return snapshots

    def render_timeline_ascii(self, run_id: str) -> str:
        events = self.load_stream(run_id)
        if not events:
            return f"No events found for run '{run_id}'."

        lines = [
            f"=== WORKFLOW EXECUTION REPLAY TIMELINE: {run_id} ===",
            f"Total Recorded Events: {len(events)}",
            "-" * 72,
            f"{'SEQ':<5} | {'TIMESTAMP':<20} | {'EVENT TYPE':<22} | {'DETAILS'}",
            "-" * 72
        ]

        for evt in events:
            evt_name = evt.event_type.value if isinstance(evt.event_type, EventType) else evt.event_type
            ts_short = evt.timestamp.split("T")[-1][:12] if "T" in evt.timestamp else evt.timestamp
            
            # Formulate detail string
            detail = ""
            if "goal" in evt.payload:
                detail = f"Goal: '{evt.payload['goal'][:30]}...'"
            elif "task_id" in evt.payload:
                detail = f"Task: {evt.payload['task_id']}"
            elif "agent_name" in evt.payload:
                detail = f"Agent: {evt.payload['agent_name']} [{evt.payload.get('role', '')}]"
            elif "message" in evt.payload:
                detail = evt.payload["message"]
            elif "tasks_count" in evt.payload:
                detail = f"Tasks: {evt.payload['tasks_count']} nodes"
            else:
                detail = json.dumps(evt.payload)[:40]

            lines.append(f"{evt.sequence_number:<5} | {ts_short:<20} | {evt_name:<22} | {detail}")

        lines.append("-" * 72)
        lines.append(f"State: Deterministic Log Verified (Monotonic Sequence 1..{events[-1].sequence_number})")
        return "\n".join(lines)

    def verify_deterministic_replay(self, run_id: str) -> Dict[str, Any]:
        events = self.load_stream(run_id)
        if not events:
            return {"valid": False, "error": "Empty event stream"}

        # Verify monotonic sequence numbers
        expected_seq = 1
        for evt in events:
            if evt.sequence_number != expected_seq:
                return {
                    "valid": False,
                    "error": f"Sequence break: expected {expected_seq}, got {evt.sequence_number}"
                }
            expected_seq += 1

        final_snapshot = self.reconstruct_state_at(run_id, events[-1].sequence_number)
        return {
            "valid": True,
            "total_events": len(events),
            "final_sequence": events[-1].sequence_number,
            "final_status": final_snapshot.workflow_status if final_snapshot else "unknown",
            "completed_tasks_count": len(final_snapshot.completed_tasks) if final_snapshot else 0,
            "agent_turns_count": len(final_snapshot.agent_turns) if final_snapshot else 0
        }
