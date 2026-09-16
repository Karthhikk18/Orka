"""
ORKA Durable Workflow Engine (Slice 4)
Implements Temporal-style event-sourced durable execution and state checkpointing.
"""

import time
import logging
from typing import Optional, List, Dict, Any
from orka_workflow.schemas import WorkflowSpec, ExecutionResult, TaskSpec
from orka_workflow.events import EventStore, OrkaEvent, EventType
from orka_workflow.broker import (
    EventBroker,
    TOPIC_EVENTS_LIFECYCLE,
    TOPIC_TASKS_DISPATCH
)
from orka_workflow.executor import KernelExecutor

logger = logging.getLogger("orka.durable")

class DurableWorkflowEngine:
    """
    Temporal-patterned Durable Execution Engine.
    Guarantees that every state transition is committed to the EventStore
    and published to the EventBroker before advancing.
    Can resume interrupted workflows without repeating completed tasks.
    """
    def __init__(self, event_store: EventStore, broker: EventBroker):
        self.event_store = event_store
        self.broker = broker
        self.executor = KernelExecutor()

    def _emit_event(self, run_id: str, event_type: EventType, payload: Dict[str, Any], metadata: Optional[Dict[str, Any]] = None) -> OrkaEvent:
        evt = OrkaEvent(
            run_id=run_id,
            event_type=event_type,
            payload=payload,
            metadata=metadata or {}
        )
        saved_evt = self.event_store.append(evt)
        self.broker.publish(TOPIC_EVENTS_LIFECYCLE, saved_evt)
        return saved_evt

    def execute_workflow(self, spec: WorkflowSpec, run_id: Optional[str] = None) -> List[ExecutionResult]:
        run_id = run_id or spec.metadata.id
        
        # 1. Workflow Created Checkpoint
        self._emit_event(
            run_id=run_id,
            event_type=EventType.WORKFLOW_CREATED,
            payload={
                "workflow_id": spec.metadata.id,
                "name": spec.metadata.name,
                "goal": spec.metadata.description,
                "tasks_count": len(spec.tasks)
            }
        )

        # 2. Compilation Completed Checkpoint
        self._emit_event(
            run_id=run_id,
            event_type=EventType.COMPILATION_COMPLETED,
            payload={
                "version": spec.version,
                "tasks_count": len(spec.tasks),
                "policies": spec.policies.to_dict() if spec.policies else {}
            }
        )

        # 3. Durable Execution of Tasks in DAG order
        completed_task_ids = set()
        results: List[ExecutionResult] = []

        for task in spec.tasks:
            # Check dependencies
            missing_deps = [dep for dep in task.depends_on if dep not in completed_task_ids]
            if missing_deps:
                error_msg = f"Task '{task.id}' cannot run; missing dependencies: {missing_deps}"
                self._emit_event(
                    run_id=run_id,
                    event_type=EventType.TASK_FAILED,
                    payload={"task_id": task.id, "error": error_msg}
                )
                self._emit_event(
                    run_id=run_id,
                    event_type=EventType.WORKFLOW_FAILED,
                    payload={"error": error_msg}
                )
                raise RuntimeError(error_msg)

            # Emit TaskScheduled & dispatch to broker
            sched_evt = self._emit_event(
                run_id=run_id,
                event_type=EventType.TASK_SCHEDULED,
                payload={"task_id": task.id, "capability": task.capability.value, "params": task.params}
            )
            self.broker.publish(TOPIC_TASKS_DISPATCH, sched_evt)

            # Emit TaskStarted
            self._emit_event(
                run_id=run_id,
                event_type=EventType.TASK_STARTED,
                payload={"task_id": task.id}
            )

            # Execute via KernelExecutor
            t0 = time.time()
            try:
                res = self.executor.execute_task(task)
                duration = round(time.time() - t0, 4)
                results.append(res)
                completed_task_ids.add(task.id)

                # Emit TaskCompleted
                self._emit_event(
                    run_id=run_id,
                    event_type=EventType.TASK_COMPLETED,
                    payload={
                        "task_id": task.id,
                        "status_code": res.status_code,
                        "stdout": res.stdout,
                        "duration_sec": duration
                    }
                )
            except Exception as ex:
                self._emit_event(
                    run_id=run_id,
                    event_type=EventType.TASK_FAILED,
                    payload={"task_id": task.id, "error": str(ex)}
                )
                self._emit_event(
                    run_id=run_id,
                    event_type=EventType.WORKFLOW_FAILED,
                    payload={"failed_task": task.id, "error": str(ex)}
                )
                raise

        # 4. Checkpoint State & Complete Workflow
        self._emit_event(
            run_id=run_id,
            event_type=EventType.STATE_CHECKPOINTED,
            payload={"completed_tasks": list(completed_task_ids)}
        )

        self._emit_event(
            run_id=run_id,
            event_type=EventType.WORKFLOW_COMPLETED,
            payload={
                "tasks_executed": len(results),
                "total_status": "SUCCESS"
            }
        )

        return results

    def resume_workflow(self, spec: WorkflowSpec, run_id: str) -> List[ExecutionResult]:
        """
        Durable replay resumption: inspects event store and executes
        only tasks that have NOT yet recorded a TaskCompleted event.
        """
        history = self.event_store.get_stream(run_id)
        already_completed = set()
        for evt in history:
            if evt.event_type == EventType.TASK_COMPLETED:
                already_completed.add(evt.payload.get("task_id"))

        logger.info(f"Resuming run '{run_id}'. Skipping already completed tasks: {already_completed}")
        
        remaining_tasks = [t for t in spec.tasks if t.id not in already_completed]
        if not remaining_tasks:
            logger.info("All tasks were already completed.")
            return []

        # Create a partial spec with remaining tasks
        partial_spec = WorkflowSpec(
            version=spec.version,
            metadata=spec.metadata,
            policies=spec.policies,
            tasks=remaining_tasks
        )
        return self.execute_workflow(partial_spec, run_id=run_id)
