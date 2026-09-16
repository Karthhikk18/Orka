import yaml
import json
import re
from typing import Dict, Any, List, Optional, Set
from datetime import datetime

from orka_workflow.schemas import (
    WorkflowSpec,
    WorkflowMetadata,
    TaskSpec,
    TaskCapability,
    PoliciesSpec,
    RetryPolicy,
    SimulationMetrics
)

class DSLParseError(Exception):
    """Raised when the DSL YAML or JSON fails schema or structural validation."""
    pass

class OrkaDSLParser:
    """
    Parses, validates, and serializes RFC-0001 compliant Orka Workflow DSL specifications.
    Supports both YAML and JSON format.
    """

    @classmethod
    def parse_yaml(cls, yaml_content: str) -> WorkflowSpec:
        """Parses a YAML string into a validated WorkflowSpec."""
        try:
            data = yaml.safe_load(yaml_content)
        except Exception as e:
            raise DSLParseError(f"Malformed YAML syntax: {str(e)}")

        if not isinstance(data, dict):
            raise DSLParseError("Root of Orka DSL document must be a dictionary/mapping.")

        return cls.from_dict(data)

    @classmethod
    def parse_json(cls, json_content: str) -> WorkflowSpec:
        """Parses a JSON string into a validated WorkflowSpec."""
        try:
            data = json.loads(json_content)
        except Exception as e:
            raise DSLParseError(f"Malformed JSON syntax: {str(e)}")

        if not isinstance(data, dict):
            raise DSLParseError("Root of Orka DSL document must be a dictionary/mapping.")

        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> WorkflowSpec:
        """Validates and constructs a WorkflowSpec instance from a parsed dictionary."""
        version = data.get("version", "orka/v1alpha1")
        if not version.startswith("orka/"):
            raise DSLParseError(f"Unsupported DSL version '{version}'. Expected 'orka/v1alpha1'.")

        metadata_dict = data.get("metadata", {})
        if not metadata_dict.get("id"):
            raise DSLParseError("Metadata must contain a non-empty 'id'.")

        metadata = WorkflowMetadata(
            id=str(metadata_dict.get("id")),
            name=str(metadata_dict.get("name", "Untitled Workflow")),
            goal=str(metadata_dict.get("goal", "")),
            description=str(metadata_dict.get("description", "")),
            project_id=metadata_dict.get("project_id"),
            owner_org_id=metadata_dict.get("owner_org_id")
        )

        policies = None
        if "policies" in data and isinstance(data["policies"], dict):
            pol_data = data["policies"]
            policies = PoliciesSpec(
                max_budget_usd=float(pol_data.get("max_budget_usd", 5.0)),
                timeout_seconds=float(pol_data.get("timeout_seconds", 1800.0)),
                sandbox_required=bool(pol_data.get("sandbox_required", True))
            )

        tasks_list = data.get("tasks", [])
        if not isinstance(tasks_list, list) or len(tasks_list) == 0:
            raise DSLParseError("Workflow must define at least one task in 'tasks'.")

        tasks: List[TaskSpec] = []
        for idx, t in enumerate(tasks_list):
            if not isinstance(t, dict):
                raise DSLParseError(f"Task at index {idx} must be a dictionary.")

            task_id = t.get("id")
            if not task_id:
                raise DSLParseError(f"Task at index {idx} is missing required 'id'.")

            cap_str = t.get("capability", "execute_shell")
            try:
                capability = TaskCapability(cap_str)
            except ValueError:
                capability = TaskCapability.EXECUTE_SHELL

            retry = None
            if "retry" in t and isinstance(t["retry"], dict):
                r = t["retry"]
                retry = RetryPolicy(
                    max_attempts=int(r.get("max_attempts", 1)),
                    backoff_seconds=float(r.get("backoff_seconds", 0.0))
                )

            tasks.append(
                TaskSpec(
                    id=str(task_id),
                    name=str(t.get("name", task_id)),
                    capability=capability,
                    params=t.get("params", {}),
                    depends_on=t.get("depends_on", []),
                    retry=retry,
                    timeout_seconds=float(t.get("timeout_seconds", 30.0))
                )
            )

        # Validate DAG dependencies and detect cycles
        cls.validate_dag(tasks)

        sim_metrics = None
        if "simulation" in data and isinstance(data["simulation"], dict):
            s = data["simulation"]
            sim_metrics = SimulationMetrics(
                estimated_duration_sec=float(s.get("estimated_duration_sec", 0.0)),
                estimated_cost_usd=float(s.get("estimated_cost_usd", 0.0)),
                complexity=str(s.get("complexity", "low")),
                required_gpus=int(s.get("required_gpus", 0)),
                risk_score=int(s.get("risk_score", 10)),
                failure_risks=s.get("failure_risks", []),
                critical_path=s.get("critical_path", []),
                parallel_groups=s.get("parallel_groups", []),
                estimated_tokens=int(s.get("estimated_tokens", 0))
            )

        return WorkflowSpec(
            version=version,
            metadata=metadata,
            tasks=tasks,
            policies=policies,
            simulation=sim_metrics
        )

    @classmethod
    def validate_dag(cls, tasks: List[TaskSpec]) -> None:
        """
        Validates that task IDs are unique, references exist, and there are no cycles.
        """
        task_ids: Set[str] = set()
        for t in tasks:
            if t.id in task_ids:
                raise DSLParseError(f"Duplicate task id '{t.id}' detected in workflow.")
            task_ids.add(t.id)

        # Check references
        for t in tasks:
            for dep in t.depends_on:
                if dep not in task_ids:
                    raise DSLParseError(
                        f"Task '{t.id}' references non-existent dependency '{dep}'."
                    )
                if dep == t.id:
                    raise DSLParseError(f"Task '{t.id}' cannot depend on itself.")

        # Kahn's algorithm for cycle detection
        in_degree: Dict[str, int] = {t.id: len(t.depends_on) for t in tasks}
        graph: Dict[str, List[str]] = {t.id: [] for t in tasks}

        for t in tasks:
            for dep in t.depends_on:
                graph[dep].append(t.id)

        queue = [tid for tid, deg in in_degree.items() if deg == 0]
        visited_count = 0

        while queue:
            curr = queue.pop(0)
            visited_count += 1
            for neighbor in graph[curr]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        if visited_count != len(tasks):
            raise DSLParseError("Cycle detected in workflow dependency DAG.")

    @classmethod
    def to_yaml(cls, spec: WorkflowSpec) -> str:
        """Serializes a WorkflowSpec to a formatted, clean YAML string conforming to RFC-0001."""
        doc: Dict[str, Any] = {
            "version": spec.version,
            "metadata": {
                "id": spec.metadata.id,
                "name": spec.metadata.name,
                "description": spec.metadata.description or spec.metadata.name,
            }
        }
        if spec.metadata.project_id:
            doc["metadata"]["project_id"] = spec.metadata.project_id
        if spec.metadata.owner_org_id:
            doc["metadata"]["owner_org_id"] = spec.metadata.owner_org_id

        if spec.policies:
            doc["policies"] = {
                "max_budget_usd": spec.policies.max_budget_usd,
                "timeout_seconds": spec.policies.timeout_seconds,
                "sandbox_required": spec.policies.sandbox_required
            }

        tasks_list = []
        for t in spec.tasks:
            task_dict: Dict[str, Any] = {
                "id": t.id,
                "name": t.name,
                "capability": t.capability.value if hasattr(t.capability, "value") else str(t.capability),
                "params": t.params,
                "depends_on": t.depends_on,
            }
            if t.retry:
                task_dict["retry"] = {
                    "max_attempts": t.retry.max_attempts,
                    "backoff_seconds": t.retry.backoff_seconds
                }
            if t.timeout_seconds != 30.0:
                task_dict["timeout_seconds"] = t.timeout_seconds
            tasks_list.append(task_dict)

        doc["tasks"] = tasks_list

        if spec.simulation:
            doc["simulation"] = {
                "estimated_duration_sec": spec.simulation.estimated_duration_sec,
                "estimated_cost_usd": spec.simulation.estimated_cost_usd,
                "complexity": spec.simulation.complexity,
                "required_gpus": spec.simulation.required_gpus,
                "risk_score": spec.simulation.risk_score,
                "critical_path": spec.simulation.critical_path,
                "failure_risks": spec.simulation.failure_risks
            }

        return yaml.dump(doc, sort_keys=False, default_flow_style=False)
