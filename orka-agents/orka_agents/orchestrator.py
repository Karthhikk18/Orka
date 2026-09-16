import time
from typing import List, Dict, Any, Tuple, Optional
from orka_agents.base import AgentRole, AgentTurnResult
from orka_agents.registry import AgentRegistry

class MultiAgentOrchestrator:
    """
    Orchestrates multi-agent team workflows, coordinating multi-turn collaboration loops
    between Planner, Coder, and QA agents while collecting artifacts and event telemetry.
    """

    def __init__(self, registry: Optional[AgentRegistry] = None, memory_engine: Optional[Any] = None):
        self.registry = registry or AgentRegistry()
        self.memory_engine = memory_engine

    def run_team_workflow(
        self,
        goal: str,
        run_id: Optional[str] = None,
        memory_engine: Optional[Any] = None
    ) -> Tuple[List[AgentTurnResult], Dict[str, Any]]:
        """
        Executes Planner -> Coder -> QA multi-turn loop for an objective goal.
        Returns a list of AgentTurnResults and a consolidated summary object.
        Optionally commits agent turns, code generation, and collaboration graph into TripleMemoryEngine.
        """
        mem = memory_engine or self.memory_engine
        session_id = run_id or f"sess_{int(time.time()*1000)}"

        # If memory engine provided, recall past solutions to guide planning
        prior_context = []
        if mem and hasattr(mem, "semantic"):
            prior_context = mem.semantic.search(goal, limit=2)

        start_time = time.time()
        turn_results: List[AgentTurnResult] = []
        pipeline_context: Dict[str, Any] = {
            "prior_solutions": [d.content for d in prior_context]
        }

        # Turn 1: Planner Agent
        planners = self.registry.get_agents_by_role(AgentRole.PLANNER)
        planner = planners[0] if planners else None
        if planner:
            planner_turn = planner.execute_turn(goal, pipeline_context)
            turn_results.append(planner_turn)
            pipeline_context["planner_artifacts"] = planner_turn.artifacts
            if mem and hasattr(mem, "session"):
                mem.session.append_history(session_id, {
                    "role": AgentRole.PLANNER.value,
                    "agent": planner_turn.agent_name,
                    "summary": planner_turn.summary
                })

        # Turn 2: Coder / Engineer Agent
        coders = self.registry.get_agents_by_role(AgentRole.CODER)
        coder = coders[0] if coders else None
        if coder:
            coder_turn = coder.execute_turn(goal, pipeline_context)
            turn_results.append(coder_turn)
            pipeline_context["coder_artifacts"] = coder_turn.artifacts
            if mem and hasattr(mem, "session"):
                mem.session.append_history(session_id, {
                    "role": AgentRole.CODER.value,
                    "agent": coder_turn.agent_name,
                    "summary": coder_turn.summary
                })
            # Index generated code into semantic memory
            gen_code = coder_turn.artifacts.get("generated_code")
            if mem and hasattr(mem, "semantic") and gen_code:
                mem.semantic.index_document(
                    doc_id=f"{session_id}:coder_output",
                    content=gen_code,
                    metadata={"session_id": session_id, "goal": goal, "role": "coder"}
                )

        # Turn 3: QA Inspector Agent
        qas = self.registry.get_agents_by_role(AgentRole.QA)
        qa = qas[0] if qas else None
        if qa:
            qa_turn = qa.execute_turn(goal, pipeline_context)
            turn_results.append(qa_turn)
            pipeline_context["qa_artifacts"] = qa_turn.artifacts
            if mem and hasattr(mem, "session"):
                mem.session.append_history(session_id, {
                    "role": AgentRole.QA.value,
                    "agent": qa_turn.agent_name,
                    "summary": qa_turn.summary
                })

        # Graph Memory: record agent collaboration handoffs
        if mem and hasattr(mem, "graph"):
            prev_agent_node = None
            for idx, turn in enumerate(turn_results):
                node_id = f"{session_id}:agent_{idx}_{turn.agent_name}"
                mem.graph.add_node(node_id, "agent", {
                    "role": turn.role.value,
                    "name": turn.agent_name,
                    "summary": turn.summary
                })
                if prev_agent_node:
                    mem.graph.add_edge(prev_agent_node, node_id, "HANDOFF_TO")
                prev_agent_node = node_id

        total_duration = round(time.time() - start_time, 4)

        final_summary = {
            "goal": goal,
            "total_agent_turns": len(turn_results),
            "planner_subtasks": len(pipeline_context.get("planner_artifacts", {}).get("subtasks", [])),
            "generated_code_len": len(pipeline_context.get("coder_artifacts", {}).get("generated_code", "")),
            "qa_score": pipeline_context.get("qa_artifacts", {}).get("qa_score", 0),
            "qa_verdict": pipeline_context.get("qa_artifacts", {}).get("verdict", "UNKNOWN"),
            "total_duration_sec": total_duration
        }

        return turn_results, final_summary
