import asyncio
import json
import time
import sys
from pathlib import Path
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from sqlmodel import select, Session
from typing import List, Dict, Any

from app.database import get_db, engine
from app.models import (
    WorkflowRun, WorkflowRunCreate, WorkflowEvent, Project, User
)
from app.auth.dependencies import get_current_active_user
from app.routers.projects import verify_org_membership

router = APIRouter(prefix="/runs", tags=["Workflow Runs"])

# Ensure orka-workflow and orka-agents packages are in Python path
workflow_pkg_path = Path(__file__).resolve().parents[3] / "orka-workflow"
agents_pkg_path = Path(__file__).resolve().parents[3] / "orka-agents"

if str(workflow_pkg_path) not in sys.path:
    sys.path.insert(0, str(workflow_pkg_path))
if str(agents_pkg_path) not in sys.path:
    sys.path.insert(0, str(agents_pkg_path))

from orka_workflow import WorkflowCompiler, KernelExecutor
from orka_agents import MultiAgentOrchestrator, AgentRole
from app.memory import get_memory_engine

import uuid
from datetime import datetime, timezone

def simulate_kernel_slice(run_id: str, goal: str, yaml_dsl: Optional[str] = None):
    """
    Executes Vertical Slice 1, 2 & 3 flow:
    Goal/YAML DSL -> Workflow Compiler/Parser -> Simulation -> Universal Execution Graph -> Multi-Agent Orchestration -> Event Store.
    """
    time.sleep(0.5)
    
    with Session(engine) as db:
        run = db.get(WorkflowRun, run_id)
        if not run:
            return
            
        run.status = "compiling"
        db.add(run)
        
        evt_comp_start = WorkflowEvent(
            id=f"evt_{uuid.uuid4().hex[:12]}",
            run_id=run.id,
            event_type="CompilationStarted",
            message="Analyzing goal intent and compiling into Orka Execution Graph (DAG)...",
            created_at=datetime.now(timezone.utc).isoformat()
        )
        db.add(evt_comp_start)
        db.commit()
        
        time.sleep(0.8)
        
        compiler = WorkflowCompiler()
        if yaml_dsl and yaml_dsl.strip():
            compiled_spec = compiler.compile_yaml(yaml_dsl)
        else:
            compiled_spec = compiler.compile_goal(goal, run_id=run.id)
        
        run.compiled_dsl = compiled_spec.model_dump_json()
        if compiled_spec.simulation:
            run.simulation_metrics = compiled_spec.simulation.model_dump_json()
            
        run.status = "executing"
        db.add(run)
        
        evt_comp_done = WorkflowEvent(
            id=f"evt_{uuid.uuid4().hex[:12]}",
            run_id=run.id,
            event_type="CompilationCompleted",
            message=f"Objective compiled into Orka DSL ({len(compiled_spec.tasks)} task nodes generated). Graph validated.",
            metadata_json=compiled_spec.model_dump_json(),
            created_at=datetime.now(timezone.utc).isoformat()
        )
        db.add(evt_comp_done)
        db.commit()
        
        time.sleep(0.8)
        
        # 2. Execute graph nodes via KernelExecutor
        executor = KernelExecutor()
        exec_results = executor.execute_workflow(compiled_spec)
        
        total_duration = 0.0
        for res in exec_results:
            total_duration += res.duration_sec
            evt_task = WorkflowEvent(
                id=f"evt_{uuid.uuid4().hex[:12]}",
                run_id=run.id,
                event_type="TaskExecuted",
                message=f"Executed task node '{res.task_name}' [{res.capability.value}]. Status: {res.status_code}.",
                metadata_json=res.model_dump_json(),
                created_at=datetime.now(timezone.utc).isoformat()
            )
            db.add(evt_task)

        # 3. Multi-Agent Core Orchestration Turns (Slice 2)
        orchestrator = MultiAgentOrchestrator()
        turn_results, multi_agent_summary = orchestrator.run_team_workflow(goal)

        for turn in turn_results:
            event_type = "AgentTurnExecuted"
            if turn.role == AgentRole.PLANNER:
                event_type = "PlannerDecomposedGoal"
            elif turn.role == AgentRole.CODER:
                event_type = "CoderGeneratedCode"
            elif turn.role == AgentRole.QA:
                event_type = "QAValidatedOutput"

            evt_agent = WorkflowEvent(
                id=f"evt_{uuid.uuid4().hex[:12]}",
                run_id=run.id,
                event_type=event_type,
                message=f"Agent '{turn.agent_name}' [{turn.role.value}] completed turn: {turn.summary}",
                metadata_json=turn.model_dump_json(),
                created_at=datetime.now(timezone.utc).isoformat()
            )
            db.add(evt_agent)

        # Complete run
        run.status = "completed"
        run.cost_usd = compiled_spec.simulation.estimated_cost_usd if compiled_spec.simulation else 0.0012
        run.duration_seconds = round(2.5 + total_duration + multi_agent_summary["total_duration_sec"], 2)
        run.updated_at = datetime.now(timezone.utc).isoformat()
        db.add(run)
        
        evt_wf_done = WorkflowEvent(
            id=f"evt_{uuid.uuid4().hex[:12]}",
            run_id=run.id,
            event_type="WorkflowCompleted",
            message=f"Multi-Agent Workflow completed successfully. QA Verdict: {multi_agent_summary['qa_verdict']} (Score: {multi_agent_summary['qa_score']}/100).",
            created_at=datetime.now(timezone.utc).isoformat()
        )
        db.add(evt_wf_done)
        db.commit()

        # 4. Commit to Triple Memory Engine (Phase 5)
        try:
            mem_engine = get_memory_engine()
            tasks_data = [
                {"id": t.id, "name": t.name, "capability": t.capability.value, "depends_on": t.depends_on}
                for t in compiled_spec.tasks
            ]
            results_data = [
                {"task_id": r.task_id, "status_code": r.status_code, "duration_sec": r.duration_sec, "stdout": r.stdout}
                for r in exec_results
            ]
            mem_engine.remember_workflow_execution(
                run_id=run.id,
                goal=goal,
                tasks=tasks_data,
                results=results_data,
                status=run.status,
                cost_usd=run.cost_usd or 0.0,
                duration_sec=run.duration_seconds or 0.0
            )
        except Exception:
            pass

@router.post("/simulate", response_model=Dict[str, Any])
def simulate_workflow_dsl(
    sim_in: WorkflowRunCreate,
    current_user: User = Depends(get_current_active_user)
):
    """
    Dry-run pre-flight simulation endpoint for Phase 3 DSL Integration.
    Compiles/parses the goal or YAML DSL and computes critical path,
    latency, token usage, cost projections, and failure risks.
    """
    compiler = WorkflowCompiler()
    if sim_in.yaml_dsl and sim_in.yaml_dsl.strip():
        try:
            spec = compiler.compile_yaml(sim_in.yaml_dsl)
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"DSL Parse Error: {str(e)}")
    else:
        spec = compiler.compile_goal(sim_in.goal or "Run workflow")

    return {
        "version": spec.version,
        "metadata": spec.metadata.to_dict(),
        "tasks_count": len(spec.tasks),
        "compiled_dsl": spec.to_dict(),
        "yaml_dsl": spec.to_yaml(),
        "simulation": spec.simulation.to_dict() if spec.simulation else None
    }

@router.post("/", response_model=WorkflowRun, status_code=status.HTTP_201_CREATED)
def create_run(
    project_id: str,
    run_in: WorkflowRunCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Triggers a new goal or YAML DSL workflow execution run under a project."""
    proj = db.get(Project, project_id)
    if not proj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found."
        )
    verify_org_membership(proj.organization_id, current_user.id, db)
    
    run_id = f"run_{uuid.uuid4().hex[:12]}"
    now_iso = datetime.now(timezone.utc).isoformat()
    db_run = WorkflowRun(
        id=run_id,
        goal=run_in.goal or "Execute YAML DSL Workflow",
        project_id=project_id,
        status="pending",
        created_at=now_iso,
        updated_at=now_iso
    )
    db.add(db_run)
    db.commit()
    db.refresh(db_run)
    
    evt = WorkflowEvent(
        id=f"evt_{uuid.uuid4().hex[:12]}",
        run_id=db_run.id,
        event_type="WorkflowCreated",
        message=f"Initialized workflow execution run for goal: '{db_run.goal}'",
        created_at=now_iso
    )
    db.add(evt)
    db.commit()
    db.refresh(db_run)
    
    background_tasks.add_task(
        simulate_kernel_slice, 
        db_run.id, 
        db_run.goal,
        run_in.yaml_dsl
    )
    
    return db_run

@router.get("/{run_id}", response_model=Dict[str, Any])
def get_run_details(
    run_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Fetches details and DSL configuration for a specific run."""
    run = db.get(WorkflowRun, run_id)
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow run not found."
        )
        
    proj = db.get(Project, run.project_id)
    verify_org_membership(proj.organization_id, current_user.id, db)
    
    dsl = json.loads(run.compiled_dsl) if run.compiled_dsl else None
    sim = json.loads(run.simulation_metrics) if run.simulation_metrics else None
    
    return {
        "id": run.id,
        "goal": run.goal,
        "status": run.status,
        "cost_usd": run.cost_usd,
        "duration_seconds": run.duration_seconds,
        "project_id": run.project_id,
        "compiled_dsl": dsl,
        "simulation_metrics": sim,
        "created_at": run.created_at,
        "updated_at": run.updated_at
    }

@router.get("/{run_id}/events", response_model=List[WorkflowEvent])
def get_run_events(
    run_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Retrieves all trace events for a specific execution run."""
    run = db.get(WorkflowRun, run_id)
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow run not found."
        )
        
    proj = db.get(Project, run.project_id)
    verify_org_membership(proj.organization_id, current_user.id, db)
    
    return db.exec(
        select(WorkflowEvent)
        .where(WorkflowEvent.run_id == run_id)
        .order_by(WorkflowEvent.created_at.asc())
    ).all()

@router.get("/", response_model=List[WorkflowRun])
def list_project_runs(
    project_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Lists historical execution runs under a project."""
    proj = db.get(Project, project_id)
    if not proj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found."
        )
    verify_org_membership(proj.organization_id, current_user.id, db)
    
    return db.exec(
        select(WorkflowRun)
        .where(WorkflowRun.project_id == project_id)
        .order_by(WorkflowRun.created_at.desc())
    ).all()

@router.post("/{run_id}/replay", response_model=Dict[str, Any])
def replay_workflow_run(
    run_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Phase 4: Deterministic Event Sourcing Replay Endpoint.
    Reconstructs execution graph state step-by-step from immutable event store logs,
    providing time-travel inspection and sequence integrity verification.
    """
    from orka_workflow.events import SQLAlchemyEventStore, OrkaEvent, EventType
    from orka_workflow.replay import WorkflowReplayer

    run = db.get(WorkflowRun, run_id)
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow run not found."
        )

    proj = db.get(Project, run.project_id)
    verify_org_membership(proj.organization_id, current_user.id, db)

    db_events = db.exec(
        select(WorkflowEvent)
        .where(WorkflowEvent.run_id == run_id)
        .order_by(WorkflowEvent.created_at.asc())
    ).all()

    if not db_events:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No events recorded for this workflow run to replay."
        )

    # Populate in-memory event store from DB events
    mem_store = SQLAlchemyEventStore("sqlite:///:memory:")
    for idx, e in enumerate(db_events, start=1):
        evt_type = EventType.WORKFLOW_COMPLETED
        for et in EventType:
            if et.value == e.event_type:
                evt_type = et
                break

        payload = {}
        if e.metadata_json:
            try:
                payload = json.loads(e.metadata_json)
            except Exception:
                payload = {"message": e.message}
        else:
            payload = {"message": e.message}

        mem_store.append(OrkaEvent(
            event_id=e.id,
            run_id=run_id,
            event_type=evt_type,
            sequence_number=idx,
            timestamp=e.created_at,
            payload=payload,
            metadata={"source": "relational_db"}
        ))

    replayer = WorkflowReplayer(mem_store)
    verification = replayer.verify_deterministic_replay(run_id)
    timeline_ascii = replayer.render_timeline_ascii(run_id)
    snapshots = replayer.replay_step_by_step(run_id)

    return {
        "run_id": run_id,
        "verification": verification,
        "timeline_ascii": timeline_ascii,
        "total_snapshots": len(snapshots),
        "snapshots": [s.to_dict() for s in snapshots]
    }

