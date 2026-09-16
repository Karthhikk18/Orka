import pytest
from orka_workflow.events import (
    EventType,
    OrkaEvent,
    SQLAlchemyEventStore
)

class TestOrkaEventStore:
    def test_event_serialization_roundtrip(self):
        evt = OrkaEvent(
            run_id="run_test_123",
            event_type=EventType.WORKFLOW_CREATED,
            sequence_number=1,
            payload={"goal": "Deploy microservice"},
            metadata={"source": "api"}
        )
        d = evt.to_dict()
        assert d["run_id"] == "run_test_123"
        assert d["event_type"] == "WorkflowCreated"
        assert d["sequence_number"] == 1

        restored = OrkaEvent.from_dict(d)
        assert restored.run_id == evt.run_id
        assert restored.event_type == EventType.WORKFLOW_CREATED
        assert restored.payload == evt.payload

    def test_monotonic_sequence_numbering(self):
        store = SQLAlchemyEventStore("sqlite:///:memory:")
        run_id = "run_monotonic_check"

        evt1 = OrkaEvent(run_id=run_id, event_type=EventType.WORKFLOW_CREATED, payload={"step": 1})
        store.append(evt1)
        assert evt1.sequence_number == 1

        evt2 = OrkaEvent(run_id=run_id, event_type=EventType.COMPILATION_STARTED, payload={"step": 2})
        store.append(evt2)
        assert evt2.sequence_number == 2

        evt3 = OrkaEvent(run_id=run_id, event_type=EventType.COMPILATION_COMPLETED, payload={"step": 3})
        store.append(evt3)
        assert evt3.sequence_number == 3

        # Stream should return 3 ordered events
        stream = store.get_stream(run_id)
        assert len(stream) == 3
        assert [e.sequence_number for e in stream] == [1, 2, 3]

    def test_batch_append(self):
        store = SQLAlchemyEventStore("sqlite:///:memory:")
        run_id = "run_batch_test"

        events = [
            OrkaEvent(run_id=run_id, event_type=EventType.TASK_SCHEDULED, payload={"task": "t1"}),
            OrkaEvent(run_id=run_id, event_type=EventType.TASK_STARTED, payload={"task": "t1"}),
            OrkaEvent(run_id=run_id, event_type=EventType.TASK_COMPLETED, payload={"task": "t1"})
        ]

        persisted = store.append_batch(events)
        assert len(persisted) == 3
        assert [e.sequence_number for e in persisted] == [1, 2, 3]

        history = store.get_stream(run_id)
        assert len(history) == 3
        assert history[2].event_type == EventType.TASK_COMPLETED
