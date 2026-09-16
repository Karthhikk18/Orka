from typing import List, Dict, Set, Tuple
from collections import defaultdict

from orka_workflow.schemas import (
    WorkflowSpec,
    TaskSpec,
    TaskCapability,
    SimulationMetrics
)

# Standard capability baseline heuristics (duration in sec, cost in USD, tokens)
CAPABILITY_HEURISTICS: Dict[TaskCapability, Dict[str, float]] = {
    TaskCapability.EXECUTE_SHELL: {"duration": 0.8, "cost": 0.0002, "tokens": 0, "gpus": 0},
    TaskCapability.PYTHON_CODE: {"duration": 1.2, "cost": 0.0005, "tokens": 150, "gpus": 0},
    TaskCapability.HTTP_REQUEST: {"duration": 0.6, "cost": 0.0001, "tokens": 80, "gpus": 0},
    TaskCapability.LLM_QUERY: {"duration": 2.0, "cost": 0.0025, "tokens": 1200, "gpus": 0},
    TaskCapability.GIT_OPERATION: {"duration": 1.5, "cost": 0.0003, "tokens": 0, "gpus": 0},
    TaskCapability.RUN_TESTS: {"duration": 3.0, "cost": 0.0010, "tokens": 200, "gpus": 0},
    TaskCapability.BUILD_CONTAINER: {"duration": 4.5, "cost": 0.0040, "tokens": 0, "gpus": 0},
    TaskCapability.HUMAN_APPROVAL: {"duration": 15.0, "cost": 0.0000, "tokens": 50, "gpus": 0},
    TaskCapability.DEPLOY_KUBERNETES: {"duration": 3.5, "cost": 0.0030, "tokens": 0, "gpus": 0},
}

class WorkflowSimulator:
    """
    Simulates execution of an Orka DAG workflow.
    Calculates critical path, expected duration, token usage, cost projections,
    and failure risk assessments before physical execution.
    """

    @classmethod
    def simulate(cls, spec: WorkflowSpec) -> SimulationMetrics:
        tasks = spec.tasks
        if not tasks:
            return SimulationMetrics(
                estimated_duration_sec=0.0,
                estimated_cost_usd=0.0,
                complexity="low",
                required_gpus=0,
                risk_score=0,
                failure_risks=[],
                critical_path=[],
                parallel_groups=[],
                estimated_tokens=0
            )

        task_map: Dict[str, TaskSpec] = {t.id: t for t in tasks}

        # 1. Calculate per-task durations and cost
        task_durations: Dict[str, float] = {}
        total_cost = 0.0
        total_tokens = 0
        required_gpus = 0

        for t in tasks:
            h = CAPABILITY_HEURISTICS.get(t.capability, {"duration": 1.0, "cost": 0.0005, "tokens": 100, "gpus": 0})
            duration = h["duration"]
            # Multiply duration and cost if retry attempts are configured
            attempts = t.retry.max_attempts if t.retry else 1
            cost = h["cost"]
            tokens = int(h["tokens"])

            task_durations[t.id] = duration
            total_cost += cost
            total_tokens += tokens
            if h.get("gpus", 0) > required_gpus:
                required_gpus = int(h.get("gpus", 0))

        # 2. Critical Path and Topological Stages
        parallel_groups = cls._compute_parallel_stages(tasks)
        critical_path, path_duration = cls._compute_critical_path(tasks, task_durations)

        # 3. Analyze Failure Risks
        risk_score, failure_risks = cls._analyze_risks(spec, task_map, critical_path)

        # 4. Determine Complexity
        if len(tasks) <= 2 and len(critical_path) <= 2:
            complexity = "low"
        elif len(tasks) <= 5 and len(critical_path) <= 4:
            complexity = "medium"
        else:
            complexity = "high"

        return SimulationMetrics(
            estimated_duration_sec=round(path_duration, 2),
            estimated_cost_usd=round(total_cost, 4),
            complexity=complexity,
            required_gpus=required_gpus,
            risk_score=risk_score,
            failure_risks=failure_risks,
            critical_path=critical_path,
            parallel_groups=parallel_groups,
            estimated_tokens=total_tokens
        )

    @classmethod
    def _compute_parallel_stages(cls, tasks: List[TaskSpec]) -> List[List[str]]:
        """Groups tasks into parallel stages based on topological depth."""
        task_ids = [t.id for t in tasks]
        in_degree = {t.id: len(t.depends_on) for t in tasks}
        dependents = defaultdict(list)
        for t in tasks:
            for dep in t.depends_on:
                dependents[dep].append(t.id)

        current_stage = [tid for tid in task_ids if in_degree[tid] == 0]
        stages: List[List[str]] = []

        while current_stage:
            stages.append(current_stage)
            next_stage = []
            for tid in current_stage:
                for child in dependents[tid]:
                    in_degree[child] -= 1
                    if in_degree[child] == 0:
                        next_stage.append(child)
            current_stage = next_stage

        return stages

    @classmethod
    def _compute_critical_path(
        cls, tasks: List[TaskSpec], durations: Dict[str, float]
    ) -> Tuple[List[str], float]:
        """Finds the longest latency path from any root to any terminal node."""
        task_map = {t.id: t for t in tasks}
        memo: Dict[str, Tuple[List[str], float]] = {}

        def get_longest_path(tid: str) -> Tuple[List[str], float]:
            if tid in memo:
                return memo[tid]

            t = task_map[tid]
            t_dur = durations[tid]

            if not t.depends_on:
                memo[tid] = ([tid], t_dur)
                return memo[tid]

            best_parent_path: List[str] = []
            best_parent_dur = 0.0

            for dep in t.depends_on:
                p_path, p_dur = get_longest_path(dep)
                if p_dur > best_parent_dur:
                    best_parent_dur = p_dur
                    best_parent_path = p_path

            result = (best_parent_path + [tid], best_parent_dur + t_dur)
            memo[tid] = result
            return result

        longest_path: List[str] = []
        max_duration = 0.0

        for t in tasks:
            path, dur = get_longest_path(t.id)
            if dur > max_duration:
                max_duration = dur
                longest_path = path

        return longest_path, max_duration

    @classmethod
    def _analyze_risks(
        cls, spec: WorkflowSpec, task_map: Dict[str, TaskSpec], critical_path: List[str]
    ) -> Tuple[int, List[str]]:
        """Calculates a risk score (0-100) and actionable warning diagnostics."""
        risks: List[str] = []
        score = 10  # Base baseline risk

        # Risk: Network or Git tasks without retries
        unretried_network = [
            t.id for t in task_map.values()
            if t.capability in (TaskCapability.HTTP_REQUEST, TaskCapability.GIT_OPERATION)
            and (not t.retry or t.retry.max_attempts <= 1)
        ]
        if unretried_network:
            score += 20
            risks.append(f"Network tasks {unretried_network} lack retry policies (transient failure risk).")

        # Risk: Deep dependency chains
        if len(critical_path) >= 4:
            score += 15
            risks.append(f"Long critical path ({len(critical_path)} sequential hops) amplifies cascading delay.")

        # Risk: Human approval gates
        human_gates = [t.id for t in task_map.values() if t.capability == TaskCapability.HUMAN_APPROVAL]
        if human_gates:
            score += 10
            risks.append(f"Workflow contains human approval gate(s) {human_gates} (potential unbounded latency).")

        # Risk: Container or Kubernetes without sandbox policy
        privileged_ops = [
            t.id for t in task_map.values()
            if t.capability in (TaskCapability.BUILD_CONTAINER, TaskCapability.DEPLOY_KUBERNETES)
        ]
        if privileged_ops and (not spec.policies or not spec.policies.sandbox_required):
            score += 25
            risks.append("Privileged build/deploy operations configured without mandatory sandbox isolation.")

        # Risk: Budget limits
        if spec.policies and spec.simulation and spec.simulation.estimated_cost_usd > spec.policies.max_budget_usd:
            score += 30
            risks.append("Estimated workflow cost exceeds configured maximum budget policy.")

        score = min(100, score)
        return score, risks
