from enum import Enum
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import dataclasses

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

class TaskCapability(str, Enum):
    EXECUTE_SHELL = "execute_shell"
    PYTHON_CODE = "python_code"
    HTTP_REQUEST = "http_request"
    LLM_QUERY = "llm_query"
    GIT_OPERATION = "git_operation"
    RUN_TESTS = "run_tests"
    BUILD_CONTAINER = "build_container"
    HUMAN_APPROVAL = "human_approval"
    DEPLOY_KUBERNETES = "deploy_kubernetes"

class BaseOrkaSchema:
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

    def to_dict(self) -> Dict[str, Any]:
        return self.model_dump()

    def to_yaml(self) -> str:
        data = self.model_dump()
        if HAS_YAML:
            return yaml.dump(data, sort_keys=False, default_flow_style=False)
        return json.dumps(data, indent=2)

@dataclasses.dataclass
class RetryPolicy(BaseOrkaSchema):
    max_attempts: int = 1
    backoff_seconds: float = 0.0

@dataclasses.dataclass
class PoliciesSpec(BaseOrkaSchema):
    max_budget_usd: float = 5.0
    timeout_seconds: float = 1800.0
    sandbox_required: bool = True

@dataclasses.dataclass
class TaskSpec(BaseOrkaSchema):
    id: str
    name: str
    capability: TaskCapability
    params: Dict[str, Any] = dataclasses.field(default_factory=dict)
    depends_on: List[str] = dataclasses.field(default_factory=list)
    retry: Optional[RetryPolicy] = None
    timeout_seconds: float = 30.0

@dataclasses.dataclass
class WorkflowMetadata(BaseOrkaSchema):
    id: str
    name: str
    goal: str = ""
    description: str = ""
    project_id: Optional[str] = None
    owner_org_id: Optional[str] = None
    created_at: datetime = dataclasses.field(default_factory=datetime.utcnow)

@dataclasses.dataclass
class SimulationMetrics(BaseOrkaSchema):
    estimated_duration_sec: float
    estimated_cost_usd: float
    complexity: str  # "low", "medium", "high"
    required_gpus: int = 0
    risk_score: int = 10  # 0 to 100
    failure_risks: List[str] = dataclasses.field(default_factory=list)
    critical_path: List[str] = dataclasses.field(default_factory=list)
    parallel_groups: List[List[str]] = dataclasses.field(default_factory=list)
    estimated_tokens: int = 0

@dataclasses.dataclass
class WorkflowSpec(BaseOrkaSchema):
    metadata: WorkflowMetadata
    tasks: List[TaskSpec]
    version: str = "orka/v1alpha1"
    policies: Optional[PoliciesSpec] = None
    simulation: Optional[SimulationMetrics] = None

@dataclasses.dataclass
class ExecutionResult(BaseOrkaSchema):
    task_id: str
    task_name: str
    capability: TaskCapability
    status_code: int  # 0 for success, non-zero for failure
    stdout: str
    stderr: str = ""
    duration_sec: float = 0.0
    metadata: Dict[str, Any] = dataclasses.field(default_factory=dict)
