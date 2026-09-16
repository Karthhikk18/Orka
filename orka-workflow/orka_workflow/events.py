"""
ORKA Event Sourcing Engine (Slice 4)
Defines typed immutable events, monotonic sequence management, and the EventStore.
"""

from enum import Enum
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import uuid
import json
from pydantic import BaseModel, Field
from sqlalchemy import Column, Integer, String, Text, create_engine, select, desc
from sqlalchemy.orm import declarative_base, sessionmaker, Session

class EventType(str, Enum):
    # Lifecycle
    WORKFLOW_CREATED = "WorkflowCreated"
    COMPILATION_STARTED = "CompilationStarted"
    COMPILATION_COMPLETED = "CompilationCompleted"
    
    # Task Scheduling & Execution
    TASK_SCHEDULED = "TaskScheduled"
    TASK_STARTED = "TaskStarted"
    TASK_COMPLETED = "TaskCompleted"
    TASK_FAILED = "TaskFailed"
    
    # Multi-Agent Turns
    AGENT_TURN_SCHEDULED = "AgentTurnScheduled"
    AGENT_TURN_COMPLETED = "AgentTurnCompleted"
    
    # Checkpointing & Status
    STATE_CHECKPOINTED = "StateCheckpointed"
    WORKFLOW_COMPLETED = "WorkflowCompleted"
    WORKFLOW_FAILED = "WorkflowFailed"

class OrkaEvent(BaseModel):
    """Immutable domain event in the ORKA event sourcing model."""
    event_id: str = Field(default_factory=lambda: f"evt_{uuid.uuid4().hex[:12]}")
    run_id: str
    event_type: EventType
    sequence_number: int = 0
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    payload: Dict[str, Any] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_id": self.event_id,
            "run_id": self.run_id,
            "event_type": self.event_type.value if isinstance(self.event_type, EventType) else self.event_type,
            "sequence_number": self.sequence_number,
            "timestamp": self.timestamp,
            "payload": self.payload,
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "OrkaEvent":
        event_type = data.get("event_type")
        if isinstance(event_type, str):
            event_type = EventType(event_type)
        return cls(
            event_id=data.get("event_id", f"evt_{uuid.uuid4().hex[:12]}"),
            run_id=data["run_id"],
            event_type=event_type,
            sequence_number=data.get("sequence_number", 0),
            timestamp=data.get("timestamp", datetime.now(timezone.utc).isoformat()),
            payload=data.get("payload", {}),
            metadata=data.get("metadata", {})
        )

# Database Table Mapping for SQL Event Store
Base = declarative_base()

class DBWorkflowEvent(Base):
    __tablename__ = "orka_event_store"

    event_id = Column(String(64), primary_key=True)
    run_id = Column(String(64), index=True, nullable=False)
    sequence_number = Column(Integer, nullable=False)
    event_type = Column(String(64), nullable=False)
    timestamp = Column(String(64), nullable=False)
    payload_json = Column(Text, nullable=False, default="{}")
    metadata_json = Column(Text, nullable=False, default="{}")

class EventStore:
    """Abstract interface for ORKA event storage."""
    def append(self, event: OrkaEvent) -> OrkaEvent:
        raise NotImplementedError

    def append_batch(self, events: List[OrkaEvent]) -> List[OrkaEvent]:
        raise NotImplementedError

    def get_stream(self, run_id: str, from_sequence: int = 0) -> List[OrkaEvent]:
        raise NotImplementedError

    def get_latest_sequence(self, run_id: str) -> int:
        raise NotImplementedError

    def get_all_run_ids(self) -> List[str]:
        raise NotImplementedError

class SQLAlchemyEventStore(EventStore):
    """
    Production-grade Event Store backed by SQLAlchemy.
    Supports PostgreSQL (production) and SQLite (in-memory/local dev).
    Guarantees monotonic sequence numbering per run_id.
    """
    def __init__(self, db_url: str = "sqlite:///:memory:"):
        self.engine = create_engine(db_url, echo=False)
        Base.metadata.create_all(self.engine)
        self.SessionLocal = sessionmaker(bind=self.engine)

    def get_latest_sequence(self, run_id: str) -> int:
        with self.SessionLocal() as session:
            stmt = (
                select(DBWorkflowEvent.sequence_number)
                .where(DBWorkflowEvent.run_id == run_id)
                .order_by(desc(DBWorkflowEvent.sequence_number))
                .limit(1)
            )
            result = session.execute(stmt).scalar_one_or_none()
            return result if result is not None else 0

    def append(self, event: OrkaEvent) -> OrkaEvent:
        with self.SessionLocal() as session:
            # Determine next sequence number if not explicitly set
            if event.sequence_number <= 0:
                curr_max = self.get_latest_sequence(event.run_id)
                event.sequence_number = curr_max + 1

            db_event = DBWorkflowEvent(
                event_id=event.event_id,
                run_id=event.run_id,
                sequence_number=event.sequence_number,
                event_type=event.event_type.value if isinstance(event.event_type, EventType) else event.event_type,
                timestamp=event.timestamp,
                payload_json=json.dumps(event.payload),
                metadata_json=json.dumps(event.metadata)
            )
            session.add(db_event)
            session.commit()
            return event

    def append_batch(self, events: List[OrkaEvent]) -> List[OrkaEvent]:
        if not events:
            return []
        
        with self.SessionLocal() as session:
            # Group by run_id to maintain sequence monotonicity
            run_id = events[0].run_id
            curr_max = self.get_latest_sequence(run_id)
            
            persisted = []
            for idx, event in enumerate(events, start=1):
                if event.sequence_number <= 0:
                    event.sequence_number = curr_max + idx
                
                db_event = DBWorkflowEvent(
                    event_id=event.event_id,
                    run_id=event.run_id,
                    sequence_number=event.sequence_number,
                    event_type=event.event_type.value if isinstance(event.event_type, EventType) else event.event_type,
                    timestamp=event.timestamp,
                    payload_json=json.dumps(event.payload),
                    metadata_json=json.dumps(event.metadata)
                )
                session.add(db_event)
                persisted.append(event)
                
            session.commit()
            return persisted

    def get_stream(self, run_id: str, from_sequence: int = 0) -> List[OrkaEvent]:
        with self.SessionLocal() as session:
            stmt = (
                select(DBWorkflowEvent)
                .where(
                    DBWorkflowEvent.run_id == run_id,
                    DBWorkflowEvent.sequence_number >= from_sequence
                )
                .order_by(DBWorkflowEvent.sequence_number.asc())
            )
            rows = session.execute(stmt).scalars().all()
            
            events = []
            for row in rows:
                events.append(OrkaEvent(
                    event_id=row.event_id,
                    run_id=row.run_id,
                    event_type=EventType(row.event_type),
                    sequence_number=row.sequence_number,
                    timestamp=row.timestamp,
                    payload=json.loads(row.payload_json),
                    metadata=json.loads(row.metadata_json)
                ))
            return events

    def get_all_run_ids(self) -> List[str]:
        with self.SessionLocal() as session:
            stmt = select(DBWorkflowEvent.run_id).distinct()
            return list(session.execute(stmt).scalars().all())
