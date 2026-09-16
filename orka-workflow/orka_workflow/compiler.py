import uuid
from typing import List, Dict, Set, Optional
from datetime import datetime, timezone

from orka_workflow.schemas import (
    WorkflowSpec,
    WorkflowMetadata,
    TaskSpec,
    TaskCapability,
    PoliciesSpec,
    RetryPolicy,
    SimulationMetrics
)
from orka_workflow.simulator import WorkflowSimulator
from orka_workflow.dsl import OrkaDSLParser, DSLParseError

class CompilerValidationError(Exception):
    """Raised when an execution graph contains invalid dependencies or cycles."""
    pass

class WorkflowCompiler:
    """
    Compiles natural language execution goals or AST definitions into strongly-typed
    validated Orka DSL v1alpha1 Execution Graphs (DAGs) with pre-flight simulation telemetry.
    """

    def compile_goal(self, goal: str, run_id: Optional[str] = None) -> WorkflowSpec:
        """
        Parses goal intent, generates task DAG nodes, validates dependencies/cycles,
        and computes pre-flight simulation metrics.
        """
        if not run_id:
            run_id = f"run_{uuid.uuid4().hex[:12]}"

        goal_lower = goal.lower()
        tasks: List[TaskSpec] = []

        # Goal Intent Mapping
        if any(kw in goal_lower for kw in ["deploy", "ci/cd", "pipeline", "docker", "k8s"]):
            tasks.extend([
                TaskSpec(
                    id="task_1",
                    name="Clone Code Repository",
                    capability=TaskCapability.GIT_OPERATION,
                    params={"repo": "orka/app", "branch": "main"},
                    retry=RetryPolicy(max_attempts=3, backoff_seconds=5.0),
                    depends_on=[]
                ),
                TaskSpec(
                    id="task_2",
                    name="Run Automated Test Suites",
                    capability=TaskCapability.RUN_TESTS,
                    params={"framework": "pytest", "min_coverage": 80},
                    retry=RetryPolicy(max_attempts=2, backoff_seconds=10.0),
                    depends_on=["task_1"]
                ),
                TaskSpec(
                    id="task_3",
                    name="Build & Tag Container",
                    capability=TaskCapability.BUILD_CONTAINER,
                    params={"dockerfile": "./Dockerfile", "tag": "latest"},
                    depends_on=["task_2"]
                ),
                TaskSpec(
                    id="task_4",
                    name="Deploy Service to Kubernetes",
                    capability=TaskCapability.DEPLOY_KUBERNETES,
                    params={"cluster": "prod-us", "namespace": "default"},
                    depends_on=["task_3"]
                )
            ])
        elif any(kw in goal_lower for kw in ["python", "calc", "math", "revenue", "compute"]):
            tasks.append(
                TaskSpec(
                    id="task_1",
                    name="Execute Python Analytics Node",
                    capability=TaskCapability.PYTHON_CODE,
                    params={
                        "code": "result = {'status': 'processed', 'metric': 42}\nprint(f'Computed analytics result: {result}')",
                        "goal_context": goal
                    },
                    depends_on=[]
                )
            )
        elif any(kw in goal_lower for kw in ["http", "api", "fetch", "web", "url"]):
            tasks.append(
                TaskSpec(
                    id="task_1",
                    name="HTTP API Query Node",
                    capability=TaskCapability.HTTP_REQUEST,
                    params={
                        "url": "https://api.orka.ai/v1/health",
                        "method": "GET",
                        "goal_context": goal
                    },
                    retry=RetryPolicy(max_attempts=2, backoff_seconds=2.0),
                    depends_on=[]
                )
            )
        else:
            # Default Kernel shell safe execution
            tasks.append(
                TaskSpec(
                    id="task_1",
                    name="Kernel Safe Execution Node",
                    capability=TaskCapability.EXECUTE_SHELL,
                    params={
                        "command": f"echo 'ORKA Executed Goal: {goal}'",
                        "goal_context": goal
                    },
                    depends_on=[]
                )
            )

        # Validate DAG (cycle check & dependency verification)
        self.validate_graph(tasks)

        metadata = WorkflowMetadata(
            id=run_id,
            name=f"Workflow: {goal[:35]}...",
            goal=goal,
            description=f"Auto-compiled execution DAG for objective: '{goal}'",
            created_at=datetime.now(timezone.utc)
        )

        policies = PoliciesSpec(
            max_budget_usd=5.0,
            timeout_seconds=600.0,
            sandbox_required=True
        )

        spec = WorkflowSpec(
            version="orka/v1alpha1",
            metadata=metadata,
            tasks=tasks,
            policies=policies
        )

        # Run pre-flight simulation engine
        sim_metrics = WorkflowSimulator.simulate(spec)
        spec.simulation = sim_metrics

        return spec

    def compile_goal_to_yaml(self, goal: str, run_id: Optional[str] = None) -> str:
        """Compiles a natural language goal into formatted Orka DSL YAML."""
        spec = self.compile_goal(goal, run_id=run_id)
        return OrkaDSLParser.to_yaml(spec)

    def compile_yaml(self, yaml_content: str) -> WorkflowSpec:
        """Parses, validates, and simulates a raw YAML DSL document."""
        try:
            spec = OrkaDSLParser.parse_yaml(yaml_content)
            # Ensure fresh simulation metrics are calculated
            spec.simulation = WorkflowSimulator.simulate(spec)
            return spec
        except DSLParseError as e:
            raise CompilerValidationError(str(e))

    def validate_graph(self, tasks: List[TaskSpec]) -> None:
        """
        Validates that all dependency references exist and there are no cycles in the DAG.
        """
        try:
            OrkaDSLParser.validate_dag(tasks)
        except DSLParseError as e:
            raise CompilerValidationError(str(e))
