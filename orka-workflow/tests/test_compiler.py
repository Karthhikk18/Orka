import unittest
from orka_workflow.compiler import WorkflowCompiler, CompilerValidationError
from orka_workflow.executor import KernelExecutor
from orka_workflow.schemas import TaskCapability, TaskSpec

class TestOrkaWorkflowCompiler(unittest.TestCase):

    def test_workflow_compiler_goal_parsing(self):
        compiler = WorkflowCompiler()
        
        # Python goal
        spec_py = compiler.compile_goal("Run python math calculation")
        self.assertEqual(len(spec_py.tasks), 1)
        self.assertEqual(spec_py.tasks[0].capability, TaskCapability.PYTHON_CODE)
        
        # HTTP goal
        spec_http = compiler.compile_goal("Fetch http api data")
        self.assertEqual(len(spec_http.tasks), 1)
        self.assertEqual(spec_http.tasks[0].capability, TaskCapability.HTTP_REQUEST)
        
        # Default Shell goal
        spec_shell = compiler.compile_goal("Check server ping")
        self.assertEqual(len(spec_shell.tasks), 1)
        self.assertEqual(spec_shell.tasks[0].capability, TaskCapability.EXECUTE_SHELL)

    def test_workflow_compiler_cycle_validation(self):
        compiler = WorkflowCompiler()
        
        task_a = TaskSpec(id="a", name="Task A", capability=TaskCapability.EXECUTE_SHELL, depends_on=["b"])
        task_b = TaskSpec(id="b", name="Task B", capability=TaskCapability.EXECUTE_SHELL, depends_on=["a"])
        
        with self.assertRaises(CompilerValidationError):
            compiler.validate_graph([task_a, task_b])

    def test_kernel_executor(self):
        compiler = WorkflowCompiler()
        executor = KernelExecutor()
        
        spec = compiler.compile_goal("Run python analytics math")
        results = executor.execute_workflow(spec)
        
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].status_code, 0)
        self.assertIn("Computed analytics result", results[0].stdout)

if __name__ == "__main__":
    unittest.main()
