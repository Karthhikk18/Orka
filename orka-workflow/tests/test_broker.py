import pytest
from orka_workflow.events import OrkaEvent, EventType
from orka_workflow.broker import (
    MemoryEventBroker,
    RedpandaBroker,
    TOPIC_EVENTS_LIFECYCLE,
    TOPIC_TASKS_DISPATCH
)

class TestOrkaBroker:
    def test_memory_broker_publish_subscribe(self):
        broker = MemoryEventBroker()
        received = []

        def handler(event: OrkaEvent):
            received.append(event)

        broker.subscribe(TOPIC_EVENTS_LIFECYCLE, handler)

        evt = OrkaEvent(
            run_id="run_b1",
            event_type=EventType.WORKFLOW_CREATED,
            payload={"msg": "Hello Broker"}
        )
        broker.publish(TOPIC_EVENTS_LIFECYCLE, evt)

        assert len(received) == 1
        assert received[0].run_id == "run_b1"
        assert received[0].payload["msg"] == "Hello Broker"

    def test_memory_broker_consume_batch(self):
        broker = MemoryEventBroker()
        
        for i in range(5):
            evt = OrkaEvent(run_id="run_batch", event_type=EventType.TASK_SCHEDULED, payload={"index": i})
            broker.publish(TOPIC_TASKS_DISPATCH, evt)

        messages = broker.consume_batch(TOPIC_TASKS_DISPATCH, max_messages=10)
        assert len(messages) == 5
        assert [m.payload["index"] for m in messages] == [0, 1, 2, 3, 4]

    def test_redpanda_broker_fallback(self):
        # Even if external Redpanda is not reachable, fallback broker guarantees seamless execution
        broker = RedpandaBroker(bootstrap_servers="localhost:9092")
        received = []

        broker.subscribe(TOPIC_EVENTS_LIFECYCLE, lambda e: received.append(e))
        evt = OrkaEvent(run_id="rp_test", event_type=EventType.WORKFLOW_COMPLETED, payload={"status": "ok"})
        broker.publish(TOPIC_EVENTS_LIFECYCLE, evt)

        assert len(received) == 1
        assert received[0].event_type == EventType.WORKFLOW_COMPLETED
