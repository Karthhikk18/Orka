from orka_agents import MultiAgentOrchestrator, AgentRole
from orka_memory import TripleMemoryEngine

def test_orchestrator_with_triple_memory():
    mem = TripleMemoryEngine()
    orchestrator = MultiAgentOrchestrator(memory_engine=mem)

    turns, summary = orchestrator.run_team_workflow(
        goal="Design and verify JWT authentication middleware",
        run_id="run_agent_mem_test"
    )

    assert len(turns) == 3
    assert summary["qa_verdict"] in ["APPROVED", "REJECTED", "PASSED"]

    # Check Session Memory history
    history = mem.session.get_history("run_agent_mem_test")
    assert len(history) == 3
    assert history[0]["role"] == AgentRole.PLANNER.value
    assert history[1]["role"] == AgentRole.CODER.value
    assert history[2]["role"] == AgentRole.QA.value

    # Check Semantic Memory
    docs = mem.semantic.search("JWT authentication middleware", limit=1)
    assert len(docs) > 0
    assert docs[0].metadata.get("role") == "coder"

    # Check Knowledge Graph
    assert len(mem.graph._nodes) >= 3
    assert len(mem.graph._edges) >= 2
