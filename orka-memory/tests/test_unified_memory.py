from orka_memory.client import TripleMemoryEngine

def test_unified_memory_workflow():
    engine = TripleMemoryEngine(db_url="sqlite:///:memory:")

    tasks = [
        {"id": "t1", "name": "Scaffold Project", "capability": "scaffolding", "depends_on": []},
        {"id": "t2", "name": "Generate Models", "capability": "code_gen", "depends_on": ["t1"]},
        {"id": "t3", "name": "Run Unit Tests", "capability": "testing", "depends_on": ["t2"]}
    ]
    results = [
        {"task_id": "t1", "status_code": 0, "duration_sec": 1.2, "stdout": "Project structure created."},
        {"task_id": "t2", "status_code": 0, "duration_sec": 2.5, "stdout": "Data models generated."},
        {"task_id": "t3", "status_code": 0, "duration_sec": 0.8, "stdout": "3 tests passed."}
    ]

    # Remember execution across all 4 tiers
    res = engine.remember_workflow_execution(
        run_id="run-unified-101",
        goal="Build and verify microservice",
        tasks=tasks,
        results=results,
        status="completed",
        cost_usd=0.012,
        duration_sec=4.5
    )

    assert res["run_id"] == "run-unified-101"
    assert res["status"] == "completed"
    assert res["tasks_indexed"] == 3

    # 1. Test Session recall
    session = engine.session.get_session("run-unified-101")
    assert session is not None
    assert session.data["summary"]["tasks_count"] == 3

    # 2. Test Relational recall
    run_rec = engine.relational.get_run("run-unified-101")
    assert run_rec["cost_usd"] == 0.012
    task_recs = engine.relational.get_task_executions("run-unified-101")
    assert len(task_recs) == 3

    # 3. Test Knowledge Graph recall
    lineage = engine.recall_workflow_lineage("run-unified-101")
    assert len(lineage.nodes) == 4  # 1 workflow + 3 tasks
    assert len(lineage.edges) == 5  # 3 CONTAINS_TASK + 2 DEPENDS_ON

    # 4. Test Semantic recall
    similar = engine.recall_similar_solutions("project structure data models", limit=2)
    assert len(similar) > 0

    # 5. Test Unified snapshot
    snapshot = engine.get_unified_snapshot("run-unified-101")
    assert snapshot.session is not None
    assert len(snapshot.relational_records) == 3
    assert snapshot.graph_lineage is not None
    assert len(snapshot.graph_lineage.nodes) == 4
