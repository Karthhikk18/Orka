import pytest
from orka_agents.worker import AsyncAgentWorker
from orka_workflow.broker import MemoryEventBroker
from orka_workflow.events import SQLAlchemyEventStore, EventType
from orka_agents.base import AgentRole

class TestAsyncAgentWorker:
    def test_worker_async_multi_agent_execution(self):
        broker = MemoryEventBroker()
        store = SQLAlchemyEventStore("sqlite:///:memory:")
        worker = AsyncAgentWorker(broker=broker, event_store=store)

        goal = "Build customer churn prediction script and validate metrics"
        run_id = "run_async_worker_test"

        turns = worker.dispatch_async_team_workflow(goal=goal, run_id=run_id)

        # 3 turns must have been processed asynchronously through the broker
        assert len(turns) == 3
        roles = [t.role for t in turns]
        assert roles == [AgentRole.PLANNER, AgentRole.CODER, AgentRole.QA]

        # Verify QA verdict and score
        qa_turn = turns[2]
        assert qa_turn.artifacts.get("qa_score") == 100
        assert qa_turn.artifacts.get("verdict") == "PASSED"

        # Verify EventStore recorded events
        stream = store.get_stream(run_id)
        assert len(stream) >= 6  # 3 scheduled + 3 completed

        completed_events = [e for e in stream if e.event_type == EventType.AGENT_TURN_COMPLETED]
        assert len(completed_events) == 3
