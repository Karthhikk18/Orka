import unittest
from orka_agents.base import AgentRole
from orka_agents.planner import PlannerAgent
from orka_agents.coder import CoderAgent
from orka_agents.qa import QAAgent
from orka_agents.registry import AgentRegistry
from orka_agents.orchestrator import MultiAgentOrchestrator

class TestOrkaMultiAgentCore(unittest.TestCase):

    def test_planner_agent_turn(self):
        planner = PlannerAgent()
        result = planner.execute_turn("Build python metric calculator", {})
        
        self.assertEqual(result.role, AgentRole.PLANNER)
        self.assertEqual(result.status_code, 0)
        self.assertIn("subtasks", result.artifacts)
        self.assertEqual(len(result.artifacts["subtasks"]), 3)

    def test_coder_agent_turn(self):
        coder = CoderAgent()
        result = coder.execute_turn("Build python metric calculator", {})
        
        self.assertEqual(result.role, AgentRole.CODER)
        self.assertEqual(result.status_code, 0)
        self.assertIn("generated_code", result.artifacts)
        self.assertEqual(result.artifacts["language"], "python")

    def test_qa_agent_turn(self):
        qa = QAAgent()
        ctx = {"coder_artifacts": {"stdout": "Calculated Financial Metrics: Revenue=$125,000.00", "generated_code": "def compute(): pass"}}
        result = qa.execute_turn("Build python metric calculator", ctx)
        
        self.assertEqual(result.role, AgentRole.QA)
        self.assertEqual(result.artifacts["verdict"], "PASSED")
        self.assertGreaterEqual(result.artifacts["qa_score"], 70)

    def test_agent_registry(self):
        registry = AgentRegistry()
        planners = registry.get_agents_by_role(AgentRole.PLANNER)
        coders = registry.get_agents_by_role(AgentRole.CODER)
        qas = registry.get_agents_by_role(AgentRole.QA)
        
        self.assertEqual(len(planners), 1)
        self.assertEqual(len(coders), 1)
        self.assertEqual(len(qas), 1)

    def test_multi_agent_orchestrator(self):
        orchestrator = MultiAgentOrchestrator()
        turn_results, summary = orchestrator.run_team_workflow("Compute profit revenue stats")
        
        self.assertEqual(len(turn_results), 3)
        self.assertEqual(summary["total_agent_turns"], 3)
        self.assertEqual(summary["qa_verdict"], "PASSED")
        self.assertGreaterEqual(summary["qa_score"], 70)

if __name__ == "__main__":
    unittest.main()
