import pytest
from orka_workflow.events import SQLAlchemyEventStore, OrkaEvent, EventType
from orka_workflow.replay import WorkflowReplayer
from orka_workflow.temporal_engine import DurableWorkflowEngine
from orka_workflow.broker import MemoryEventBroker
from orka_workflow.dsl import OrkaDSLParser

class TestWorkflowReplay:
    def test_replayer_step_by_step_and_timeline(self):
        store = SQLAlchemyEventStore("sqlite:///:memory:")
        broker = MemoryEventBroker()
        engine = DurableWorkflowEngine(store, broker)

        yaml_dsl = """version: "orka/v1alpha1"
metadata:
  id: "wf_replay_pipeline"
  name: "Replay Test Pipeline"
tasks:
  - id: "task_a"
    name: "Step A"
    capability: "python_code"
    params: { code: "print('Alpha')" }
  - id: "task_b"
    name: "Step B"
    capability: "python_code"
    params: { code: "print('Beta')" }
    depends_on: ["task_a"]
"""
        spec = OrkaDSLParser.parse_yaml(yaml_dsl)
        results = engine.execute_workflow(spec, run_id="run_replay_test")
        assert len(results) == 2

        # Replayer verification
        replayer = WorkflowReplayer(store)
        stream = replayer.load_stream("run_replay_test")
        assert len(stream) >= 5

        # Reconstruct state midway (e.g., sequence 3)
        snap_mid = replayer.reconstruct_state_at("run_replay_test", target_sequence=3)
        assert snap_mid is not None
        assert snap_mid.sequence_number == 3

        # Final snapshot
        snap_final = replayer.reconstruct_state_at("run_replay_test", target_sequence=len(stream))
        assert snap_final.workflow_status == "completed"
        assert "task_a" in snap_final.completed_tasks
        assert "task_b" in snap_final.completed_tasks

        # Verify deterministic replay integrity
        verification = replayer.verify_deterministic_replay("run_replay_test")
        assert verification["valid"] is True
        assert verification["final_status"] == "completed"
        assert verification["completed_tasks_count"] == 2

        # Render ASCII timeline
        timeline = replayer.render_timeline_ascii("run_replay_test")
        assert "WORKFLOW EXECUTION REPLAY TIMELINE" in timeline
        assert "WorkflowCompleted" in timeline
