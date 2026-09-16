import unittest
from orka_workflow.schemas import TaskCapability
from orka_workflow.dsl import OrkaDSLParser, DSLParseError

SAMPLE_RFC_0001_YAML = """
version: "orka/v1alpha1"
metadata:
  id: "wf_dep_982"
  name: "Deploy Production Backend"
  description: "Clones repository, runs test suites, builds docker image, and deploys."
  project_id: "proj_default_44"
  owner_org_id: "org_alpha_09"

policies:
  max_budget_usd: 5.00
  timeout_seconds: 1800
  sandbox_required: true

tasks:
  - id: "clone_repo"
    name: "Clone Source Code"
    capability: "git_operation"
    params:
      repo_url: "github.com/orka-ai/orka-core"
      branch: "main"
    depends_on: []
    retry:
      max_attempts: 3
      backoff_seconds: 5

  - id: "run_tests"
    name: "Execute Unit and Integration Tests"
    capability: "run_tests"
    params:
      framework: "pytest"
      coverage_min: 80
    depends_on: ["clone_repo"]
    retry:
      max_attempts: 2
      backoff_seconds: 10

  - id: "build_image"
    name: "Build and Tag Container"
    capability: "build_container"
    params:
      dockerfile: "./Dockerfile"
    depends_on: ["run_tests"]

  - id: "deploy_k8s"
    name: "Deploy Kubernetes Manifests"
    capability: "deploy_kubernetes"
    params:
      cluster: "prod-cluster-us"
      namespace: "default"
    depends_on: ["build_image"]
    retry:
      max_attempts: 2
      backoff_seconds: 30
"""

class TestOrkaDSLParser(unittest.TestCase):

    def test_parse_valid_rfc0001_yaml(self):
        spec = OrkaDSLParser.parse_yaml(SAMPLE_RFC_0001_YAML)
        self.assertEqual(spec.version, "orka/v1alpha1")
        self.assertEqual(spec.metadata.id, "wf_dep_982")
        self.assertEqual(spec.metadata.name, "Deploy Production Backend")
        self.assertIsNotNone(spec.policies)
        self.assertEqual(spec.policies.max_budget_usd, 5.00)
        self.assertTrue(spec.policies.sandbox_required)
        self.assertEqual(len(spec.tasks), 4)

        clone_task = spec.tasks[0]
        self.assertEqual(clone_task.id, "clone_repo")
        self.assertEqual(clone_task.capability, TaskCapability.GIT_OPERATION)
        self.assertEqual(clone_task.retry.max_attempts, 3)

    def test_cycle_detection_in_dsl(self):
        cyclic_yaml = """
version: "orka/v1alpha1"
metadata:
  id: "wf_cycle_test"
  name: "Cyclic Test"
tasks:
  - id: "task_a"
    name: "Task A"
    capability: "execute_shell"
    depends_on: ["task_b"]
  - id: "task_b"
    name: "Task B"
    capability: "execute_shell"
    depends_on: ["task_a"]
"""
        with self.assertRaises(DSLParseError) as ctx:
            OrkaDSLParser.parse_yaml(cyclic_yaml)
        self.assertIn("Cycle detected", str(ctx.exception))

    def test_missing_dependency_reference(self):
        invalid_yaml = """
version: "orka/v1alpha1"
metadata:
  id: "wf_missing_dep"
  name: "Missing Dep Test"
tasks:
  - id: "task_a"
    name: "Task A"
    capability: "execute_shell"
    depends_on: ["task_ghost"]
"""
        with self.assertRaises(DSLParseError) as ctx:
            OrkaDSLParser.parse_yaml(invalid_yaml)
        self.assertIn("non-existent dependency", str(ctx.exception))

    def test_yaml_serialization_roundtrip(self):
        original_spec = OrkaDSLParser.parse_yaml(SAMPLE_RFC_0001_YAML)
        serialized_yaml = OrkaDSLParser.to_yaml(original_spec)
        reparsed_spec = OrkaDSLParser.parse_yaml(serialized_yaml)

        self.assertEqual(original_spec.metadata.id, reparsed_spec.metadata.id)
        self.assertEqual(len(original_spec.tasks), len(reparsed_spec.tasks))
        self.assertEqual(original_spec.policies.max_budget_usd, reparsed_spec.policies.max_budget_usd)

if __name__ == "__main__":
    unittest.main()
