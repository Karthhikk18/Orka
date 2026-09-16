from orka_memory.relational import RelationalMemoryStore

def test_relational_workflow_runs():
    store = RelationalMemoryStore(db_url="sqlite:///:memory:")
    
    run_info = store.record_run("run-001", goal="Optimize database queries", status="pending")
    assert run_info["run_id"] == "run-001"
    assert run_info["status"] == "pending"

    updated = store.update_run("run-001", status="completed", cost_usd=0.045, duration_sec=12.3)
    assert updated is True

    run = store.get_run("run-001")
    assert run is not None
    assert run["status"] == "completed"
    assert run["cost_usd"] == 0.045
    assert run["duration_sec"] == 12.3

def test_relational_task_executions():
    store = RelationalMemoryStore(db_url="sqlite:///:memory:")
    store.record_run("run-002", goal="Multi-agent collaboration")

    store.record_task_execution(
        task_id="task-1",
        run_id="run-002",
        name="Generate Code",
        capability="code_generation",
        status_code=0,
        duration_sec=3.2,
        stdout="def add(a, b): return a + b",
        metadata={"model": "gpt-4o"}
    )
    store.record_task_execution(
        task_id="task-2",
        run_id="run-002",
        name="Security Audit",
        capability="security_audit",
        status_code=0,
        duration_sec=1.8,
        stdout="Audit clean. No vulnerabilities found.",
        metadata={"vulnerabilities": 0}
    )

    tasks = store.get_task_executions("run-002")
    assert len(tasks) == 2
    assert tasks[0]["name"] == "Generate Code"
    assert tasks[1]["name"] == "Security Audit"
    assert tasks[0]["metadata"]["model"] == "gpt-4o"

def test_relational_entities():
    store = RelationalMemoryStore(db_url="sqlite:///:memory:")
    store.store_entity("ent-1", run_id="run-003", entity_type="user_session", attributes={"user_id": "u42", "tier": "enterprise"})
    store.store_entity("ent-2", run_id="run-003", entity_type="api_key", attributes={"scope": "read_write"})

    all_entities = store.query_entities(run_id="run-003")
    assert len(all_entities) == 2

    filtered = store.query_entities(run_id="run-003", entity_type="api_key")
    assert len(filtered) == 1
    assert filtered[0]["attributes"]["scope"] == "read_write"
