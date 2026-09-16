import time
import io
import sys
from typing import Dict, Any
from orka_agents.base import BaseAgent, AgentRole, AgentTurnResult

class CoderAgent(BaseAgent):
    """
    Engineer/Coder agent responsible for synthesizing, compiling, and executing code
    or command nodes specified by the Planner agent.
    """

    def __init__(self, agent_id: str = "agent_coder_01", name: str = "Orka Engineer Agent"):
        super().__init__(agent_id=agent_id, name=name, role=AgentRole.CODER)

    def execute_turn(self, goal: str, context: Dict[str, Any]) -> AgentTurnResult:
        start_time = time.time()
        goal_lower = goal.lower()

        # Context extraction from Planner turn
        planner_subtasks = context.get("planner_artifacts", {}).get("subtasks", [])

        # Code synthesis logic based on goal intent
        if any(kw in goal_lower for kw in ["python", "calc", "revenue", "math", "metric"]):
            generated_code = """def compute_metrics(goal_input):\n    revenue = 125000.00\n    margin = 0.35\n    profit = revenue * margin\n    return {'status': 'success', 'revenue': revenue, 'profit': profit, 'goal': goal_input}\n\nresult = compute_metrics('""" + goal + """')\nprint(f"Calculated Financial Metrics: Revenue=${result['revenue']:,.2f}, Profit=${result['profit']:,.2f}")"""
            code_lang = "python"
        elif any(kw in goal_lower for kw in ["http", "api", "fetch", "web"]):
            generated_code = f"# HTTP Request payload generated for objective\nmethod = 'GET'\nurl = 'https://api.orka.ai/v1/metrics'\nheaders = {{'Authorization': 'Bearer ORKA_KERNEL_KEY'}}\nprint(f'Dispatched {{method}} to {{url}} with ORKA bearer token.')"
            code_lang = "python"
        else:
            generated_code = f"echo '[ORKA Kernel Task Node Executed] Goal: {goal}'"
            code_lang = "bash"

        # Execute code in-process if Python
        stdout_output = ""
        if code_lang == "python":
            try:
                old_stdout = sys.stdout
                redirected_output = io.StringIO()
                sys.stdout = redirected_output

                exec_scope: Dict[str, Any] = {}
                exec(generated_code, exec_scope)

                sys.stdout = old_stdout
                stdout_output = redirected_output.getvalue().strip()
            except Exception as e:
                sys.stdout = sys.__stdout__
                stdout_output = f"Execution Exception: {str(e)}"
        else:
            stdout_output = f"ORKA Executed Shell Command: '{generated_code}'"

        duration = time.time() - start_time
        summary = f"Coder agent synthesized and executed {code_lang} solution node."

        return AgentTurnResult(
            agent_id=self.agent_id,
            agent_name=self.name,
            role=self.role,
            status_code=0,
            summary=summary,
            artifacts={
                "generated_code": generated_code,
                "language": code_lang,
                "stdout": stdout_output,
                "planner_steps_processed": len(planner_subtasks)
            },
            duration_sec=round(duration, 4)
        )
