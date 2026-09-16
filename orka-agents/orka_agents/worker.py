"""
ORKA Asynchronous Agent Worker (Slice 4)
Listens on Redpanda/Kafka broker topics, executes agent turns, and streams events to the EventStore.
"""

import logging
from typing import Dict, Any, List, Optional
from orka_agents.base import AgentRole, AgentTurnResult
from orka_agents.registry import AgentRegistry
from orka_workflow.events import EventStore, OrkaEvent, EventType
from orka_workflow.broker import (
    EventBroker,
    TOPIC_AGENTS_TURNS,
    TOPIC_EVENTS_LIFECYCLE,
    TOPIC_TASKS_DISPATCH
)

logger = logging.getLogger("orka.worker")

class AsyncAgentWorker:
    """
    Asynchronous Agent Worker subscribing to broker task and turn streams.
    Executes specialized agents (Planner, Coder, QA) asynchronously and commits
    telemetry events to the EventStore.
    """
    def __init__(self, broker: EventBroker, event_store: EventStore, registry: Optional[AgentRegistry] = None):
        self.broker = broker
        self.event_store = event_store
        self.registry = registry or AgentRegistry()
        self.pipeline_context: Dict[str, Any] = {}
        self.processed_turns: List[AgentTurnResult] = []

    def handle_turn_event(self, event: OrkaEvent) -> Optional[OrkaEvent]:
        """Processes a scheduled agent turn or task from the broker."""
        if event.event_type != EventType.AGENT_TURN_SCHEDULED:
            return None

        role_str = event.payload.get("role", "")
        goal = event.payload.get("goal", "")
        run_id = event.run_id

        try:
            role = AgentRole(role_str)
        except ValueError:
            logger.error(f"Unknown agent role '{role_str}' in event {event.event_id}")
            return None

        agents = self.registry.get_agents_by_role(role)
        if not agents:
            logger.warning(f"No registered agent found for role: {role}")
            return None

        agent = agents[0]
        logger.info(f"AgentWorker dispatching turn to '{agent.name}' ({role.value}) for run '{run_id}'")

        # Execute turn
        turn_result = agent.execute_turn(goal, self.pipeline_context)
        self.processed_turns.append(turn_result)

        # Update context
        if role == AgentRole.PLANNER:
            self.pipeline_context["planner_artifacts"] = turn_result.artifacts
        elif role == AgentRole.CODER:
            self.pipeline_context["coder_artifacts"] = turn_result.artifacts
        elif role == AgentRole.QA:
            self.pipeline_context["qa_artifacts"] = turn_result.artifacts

        # Emit completion event
        completion_event = OrkaEvent(
            run_id=run_id,
            event_type=EventType.AGENT_TURN_COMPLETED,
            payload={
                "agent_name": turn_result.agent_name,
                "role": role.value,
                "summary": turn_result.summary,
                "artifacts": turn_result.artifacts,
                "duration_sec": turn_result.duration_sec
            }
        )

        persisted = self.event_store.append(completion_event)
        self.broker.publish(TOPIC_EVENTS_LIFECYCLE, persisted)
        return persisted

    def start_listening(self):
        """Subscribes worker to the agent turns topic."""
        self.broker.subscribe(TOPIC_AGENTS_TURNS, self.handle_turn_event)

    def dispatch_async_team_workflow(self, goal: str, run_id: str) -> List[AgentTurnResult]:
        """
        Coordinates a multi-agent team workflow completely over the broker:
        Publishes Planner, Coder, and QA turn events sequentially through the broker,
        allowing asynchronous workers to process each turn.
        """
        self.start_listening()
        self.processed_turns.clear()
        self.pipeline_context.clear()

        # Step 1: Dispatch Planner Turn
        planner_evt = OrkaEvent(
            run_id=run_id,
            event_type=EventType.AGENT_TURN_SCHEDULED,
            payload={"role": AgentRole.PLANNER.value, "goal": goal}
        )
        self.event_store.append(planner_evt)
        self.broker.publish(TOPIC_AGENTS_TURNS, planner_evt)

        # Step 2: Dispatch Coder Turn
        coder_evt = OrkaEvent(
            run_id=run_id,
            event_type=EventType.AGENT_TURN_SCHEDULED,
            payload={"role": AgentRole.CODER.value, "goal": goal}
        )
        self.event_store.append(coder_evt)
        self.broker.publish(TOPIC_AGENTS_TURNS, coder_evt)

        # Step 3: Dispatch QA Turn
        qa_evt = OrkaEvent(
            run_id=run_id,
            event_type=EventType.AGENT_TURN_SCHEDULED,
            payload={"role": AgentRole.QA.value, "goal": goal}
        )
        self.event_store.append(qa_evt)
        self.broker.publish(TOPIC_AGENTS_TURNS, qa_evt)

        return list(self.processed_turns)
