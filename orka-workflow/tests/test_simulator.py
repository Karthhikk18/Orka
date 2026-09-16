import unittest
from orka_workflow.dsl import OrkaDSLParser
from orka_workflow.simulator import WorkflowSimulator

PIPELINE_YAML = """
version: "orka/v1alpha1"
metadata:
  id: "wf_sim_test"
  name: "Pipeline Simulation Test"
policies:
  max_budget_usd: 1.00
  timeout_seconds: 120
  sandbox_required: true
tasks:
  - id: "step_1"
    name: "Fetch Repo"
    capability: "git_operation"
    depends_on: []
    retry:
      max_attempts: 2
      backoff_seconds: 2
  - id: "step_2a"
    name: "Run Unit Tests"
    capability: "run_tests"
    depends_on: ["step_1"]
  - id: "step_2b"
    name: "Run Lint Checks"
    capability: "execute_shell"
    depends_on: ["step_1"]
  - id: "step_3"
    name: "Build Container"
    capability: "build_container"
    depends_on: ["step_2a", "step_2b"]
"""

class TestWorkflowSimulator(unittest.TestCase):

    def test_simulation_critical_path_and_parallelism(self):
        spec = OrkaDSLParser.parse_yaml(PIPELINE_YAML)
        sim = WorkflowSimulator.simulate(spec)

        self.assertIsNotNone(sim)
        self.assertGreater(sim.estimated_duration_sec, 0.0)
        self.assertGreater(sim.estimated_cost_usd, 0.0)
        
        # Parallel stages: stage 1 = [step_1], stage 2 = [step_2a, step_2b], stage 3 = [step_3]
        self.assertEqual(len(sim.parallel_groups), 3)
        self.assertIn("step_1", sim.parallel_groups[0])
        self.assertIn("step_2a", sim.parallel_groups[1])
        self.assertIn("step_2b", sim.parallel_groups[1])
        self.assertIn("step_3", sim.parallel_groups[2])

        # Critical path should go through step_1 -> step_2a (longer than 2b) -> step_3
        self.assertEqual(sim.critical_path, ["step_1", "step_2a", "step_3"])

    def test_simulation_failure_risk_detection(self):
        risky_yaml = """
version: "orka/v1alpha1"
metadata:
  id: "wf_risky_test"
  name: "Risky Pipeline"
policies:
  max_budget_usd: 0.0001
  timeout_seconds: 30
  sandbox_required: false
tasks:
  - id: "fetch_api"
    name: "Unretried Network Call"
    capability: "http_request"
    depends_on: []
  - id: "build_docker"
    name: "Docker Build No Sandbox"
    capability: "build_container"
    depends_on: ["fetch_api"]
"""
        spec = OrkaDSLParser.parse_yaml(risky_yaml)
        sim = WorkflowSimulator.simulate(spec)

        self.assertGreaterEqual(sim.risk_score, 40)
        self.assertTrue(len(sim.failure_risks) >= 2)
        # Should flag unretried network call and privileged ops without sandbox
        risk_text = " ".join(sim.failure_risks)
        self.assertIn("lack retry", risk_text)
        self.assertIn("sandbox", risk_text)

if __name__ == "__main__":
    unittest.main()
