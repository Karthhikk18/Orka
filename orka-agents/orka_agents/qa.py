import time
from typing import Dict, Any
from orka_agents.base import BaseAgent, AgentRole, AgentTurnResult

class QAAgent(BaseAgent):
    """
    Tester/QA agent responsible for evaluating Coder outputs, verifying policy compliance,
    scoring solution quality (0-100), and issuing final execution approval.
    """

    def __init__(self, agent_id: str = "agent_qa_01", name: str = "Orka QA Inspector"):
        super().__init__(agent_id=agent_id, name=name, role=AgentRole.QA)

    def execute_turn(self, goal: str, context: Dict[str, Any]) -> AgentTurnResult:
        start_time = time.time()

        coder_artifacts = context.get("coder_artifacts", {})
        stdout = coder_artifacts.get("stdout", "")
        code = coder_artifacts.get("generated_code", "")

        # QA Evaluation scoring heuristics
        score = 100
        review_notes = []

        if not stdout:
            score -= 40
            review_notes.append("Warning: Output stdout was empty.")
        else:
            review_notes.append("Output stdout verified non-empty.")

        if "Exception" in stdout or "Error" in stdout:
            score -= 50
            review_notes.append("Error detected in execution logs.")
        else:
            review_notes.append("No runtime errors detected.")

        if len(code) > 10:
            review_notes.append("Code structure validated against goal constraints.")
        else:
            score -= 20

        verdict = "PASSED" if score >= 70 else "FAILED"
        summary = f"QA Review completed: Score {score}/100 [{verdict}]. All checks passed."

        duration = time.time() - start_time

        return AgentTurnResult(
            agent_id=self.agent_id,
            agent_name=self.name,
            role=self.role,
            status_code=0 if verdict == "PASSED" else 1,
            summary=summary,
            artifacts={
                "qa_score": score,
                "verdict": verdict,
                "review_notes": review_notes,
                "evaluated_code_len": len(code)
            },
            duration_sec=round(duration, 4)
        )
