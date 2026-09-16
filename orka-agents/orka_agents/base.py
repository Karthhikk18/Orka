from enum import Enum
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import dataclasses

class AgentRole(str, Enum):
    PLANNER = "planner"
    CODER = "coder"
    QA = "qa"
    ORCHESTRATOR = "orchestrator"

@dataclasses.dataclass
class AgentTurnResult:
    agent_id: str
    agent_name: str
    role: AgentRole
    status_code: int  # 0 for success, non-zero for error
    summary: str
    artifacts: Dict[str, Any] = dataclasses.field(default_factory=dict)
    duration_sec: float = 0.0
    created_at: datetime = dataclasses.field(default_factory=datetime.utcnow)

    def model_dump_json(self) -> str:
        def default_serializer(obj):
            if isinstance(obj, datetime):
                return obj.isoformat()
            if isinstance(obj, Enum):
                return obj.value
            if hasattr(obj, "__dict__"):
                return obj.__dict__
            return str(obj)
        return json.dumps(self, default=default_serializer, indent=2)

    def model_dump(self) -> Dict[str, Any]:
        return json.loads(self.model_dump_json())

class BaseAgent:
    """Abstract base interface for all ORKA specialized role agents."""
    
    def __init__(self, agent_id: str, name: str, role: AgentRole):
        self.agent_id = agent_id
        self.name = name
        self.role = role

    def execute_turn(self, goal: str, context: Dict[str, Any]) -> AgentTurnResult:
        raise NotImplementedError("Subclasses must implement execute_turn()")
