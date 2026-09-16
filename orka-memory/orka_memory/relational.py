import json
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List
from sqlalchemy import create_engine, Column, String, Float, Integer, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker, scoped_session

Base = declarative_base()

class WorkflowRunEntity(Base):
    __tablename__ = "orka_relational_runs"

    run_id = Column(String(128), primary_key=True)
    goal = Column(Text, nullable=False)
    status = Column(String(64), default="pending")
    cost_usd = Column(Float, default=0.0)
    duration_sec = Column(Float, default=0.0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime, nullable=True)

class TaskExecutionEntity(Base):
    __tablename__ = "orka_relational_tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String(128), index=True, nullable=False)
    run_id = Column(String(128), index=True, nullable=False)
    name = Column(String(256), nullable=False)
    capability = Column(String(128), nullable=False)
    status_code = Column(Integer, default=0)
    duration_sec = Column(Float, default=0.0)
    stdout = Column(Text, default="")
    metadata_json = Column(Text, default="{}")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class EntityMemoryModel(Base):
    __tablename__ = "orka_relational_entities"

    entity_id = Column(String(128), primary_key=True)
    run_id = Column(String(128), index=True, nullable=False)
    entity_type = Column(String(128), index=True, nullable=False)
    attributes_json = Column(Text, default="{}")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class RelationalMemoryStore:
    """
    Tier 2 Memory: Relational Data Store (PostgreSQL / SQLite via SQLAlchemy).
    Guarantees ACID transactions for workflow execution runs, tasks, and audit logs.
    """
    def __init__(self, db_url: str = "sqlite:///:memory:"):
        self.db_url = db_url
        connect_args = {"check_same_thread": False} if "sqlite" in db_url else {}
        self.engine = create_engine(db_url, connect_args=connect_args, pool_pre_ping=True)
        Base.metadata.create_all(self.engine)
        self.SessionFactory = scoped_session(sessionmaker(bind=self.engine))

    def record_run(self, run_id: str, goal: str, status: str = "pending") -> Dict[str, Any]:
        """Record or initialize a workflow run in the relational store."""
        session = self.SessionFactory()
        try:
            existing = session.query(WorkflowRunEntity).filter_by(run_id=run_id).first()
            if not existing:
                run = WorkflowRunEntity(run_id=run_id, goal=goal, status=status)
                session.add(run)
                session.commit()
                return {"run_id": run.run_id, "goal": run.goal, "status": run.status}
            return {"run_id": existing.run_id, "goal": existing.goal, "status": existing.status}
        finally:
            session.close()

    def update_run(self, run_id: str, status: str, cost_usd: float, duration_sec: float) -> bool:
        """Update run completion metrics and final state."""
        session = self.SessionFactory()
        try:
            run = session.query(WorkflowRunEntity).filter_by(run_id=run_id).first()
            if run:
                run.status = status
                run.cost_usd = cost_usd
                run.duration_sec = duration_sec
                run.completed_at = datetime.now(timezone.utc)
                session.commit()
                return True
            return False
        finally:
            session.close()

    def get_run(self, run_id: str) -> Optional[Dict[str, Any]]:
        """Fetch details of a workflow run."""
        session = self.SessionFactory()
        try:
            run = session.query(WorkflowRunEntity).filter_by(run_id=run_id).first()
            if not run:
                return None
            return {
                "run_id": run.run_id,
                "goal": run.goal,
                "status": run.status,
                "cost_usd": run.cost_usd,
                "duration_sec": run.duration_sec,
                "created_at": run.created_at.isoformat() if run.created_at else None,
                "completed_at": run.completed_at.isoformat() if run.completed_at else None
            }
        finally:
            session.close()

    def record_task_execution(
        self,
        task_id: str,
        run_id: str,
        name: str,
        capability: str,
        status_code: int,
        duration_sec: float,
        stdout: str = "",
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Record atomic execution result of a universal graph node."""
        session = self.SessionFactory()
        try:
            existing = session.query(TaskExecutionEntity).filter_by(run_id=run_id, task_id=task_id).first()
            if existing:
                existing.name = name
                existing.capability = capability
                existing.status_code = status_code
                existing.duration_sec = duration_sec
                existing.stdout = stdout
                existing.metadata_json = json.dumps(metadata or {})
            else:
                task = TaskExecutionEntity(
                    task_id=task_id,
                    run_id=run_id,
                    name=name,
                    capability=capability,
                    status_code=status_code,
                    duration_sec=duration_sec,
                    stdout=stdout,
                    metadata_json=json.dumps(metadata or {})
                )
                session.add(task)
            session.commit()
        finally:
            session.close()

    def get_task_executions(self, run_id: str) -> List[Dict[str, Any]]:
        """Retrieve all recorded task executions for a run."""
        session = self.SessionFactory()
        try:
            tasks = session.query(TaskExecutionEntity).filter_by(run_id=run_id).order_by(TaskExecutionEntity.created_at.asc()).all()
            return [
                {
                    "task_id": t.task_id,
                    "name": t.name,
                    "capability": t.capability,
                    "status_code": t.status_code,
                    "duration_sec": t.duration_sec,
                    "stdout": t.stdout,
                    "metadata": json.loads(t.metadata_json or "{}")
                }
                for t in tasks
            ]
        finally:
            session.close()

    def store_entity(self, entity_id: str, run_id: str, entity_type: str, attributes: Dict[str, Any]):
        """Persist structured entity attributes."""
        session = self.SessionFactory()
        try:
            existing = session.query(EntityMemoryModel).filter_by(entity_id=entity_id).first()
            if existing:
                existing.attributes_json = json.dumps(attributes)
            else:
                ent = EntityMemoryModel(
                    entity_id=entity_id,
                    run_id=run_id,
                    entity_type=entity_type,
                    attributes_json=json.dumps(attributes)
                )
                session.add(ent)
            session.commit()
        finally:
            session.close()

    def query_entities(self, run_id: Optional[str] = None, entity_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Query entities by run_id and/or entity_type."""
        session = self.SessionFactory()
        try:
            query = session.query(EntityMemoryModel)
            if run_id:
                query = query.filter_by(run_id=run_id)
            if entity_type:
                query = query.filter_by(entity_type=entity_type)
            results = query.all()
            return [
                {
                    "entity_id": r.entity_id,
                    "run_id": r.run_id,
                    "entity_type": r.entity_type,
                    "attributes": json.loads(r.attributes_json or "{}"),
                    "created_at": r.created_at.isoformat() if r.created_at else None
                }
                for r in results
            ]
        finally:
            session.close()
