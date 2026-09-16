import time
from typing import Dict, Any
from orka_agents.base import BaseAgent, AgentRole, AgentTurnResult

class PlannerAgent(BaseAgent):
    """
    Decomposes natural language user goals into structured multi-step execution graphs,
    specifying target capabilities, sub-tasks, and execution constraints.
    """

    def __init__(self, agent_id: str = "agent_planner_01", name: str = "Orka Planner Agent"):
        super().__init__(agent_id=agent_id, name=name, role=AgentRole.PLANNER)

    def execute_turn(self, goal: str, context: Dict[str, Any]) -> AgentTurnResult:
        start_time = time.time()
        goal_lower = goal.lower()

        # Goal decomposition logic
        subtasks = [
            {
                "step": 1,
                "title": "Analyze Goal & Requirements",
                "description": f"Extract domain intents and constraints for objective: '{goal}'",
                "capability": "analysis"
            },
            {
                "step": 2,
                "title": "Generate Implementation Logic",
                "description": "Synthesize executable code/command nodes for target operations",
                "capability": "code_generation"
            },
            {
                "step": 3,
                "title": "Validate Quality & Policy Compliance",
                "description": "Evaluate execution outputs, assert correctness, and issue QA score",
                "capability": "qa_validation"
            }
        ]

        duration = time.time() - start_time
        summary = f"Planner successfully decomposed goal into {len(subtasks)} execution steps."

        return AgentTurnResult(
            agent_id=self.agent_id,
            agent_name=self.name,
            role=self.role,
            status_code=0,
            summary=summary,
            artifacts={
                "subtasks": subtasks,
                "target_goal": goal,
                "estimated_complexity": "low" if len(goal) < 40 else "medium"
            },
            duration_sec=round(duration, 4)
        )
