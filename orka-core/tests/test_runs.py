import pytest
import asyncio
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_workflow_run_lifecycle(client: AsyncClient):
    # 1. Register and retrieve default project ID
    reg_payload = {
        "email": "runner@orka.ai",
        "password": "runnerpassword",
        "full_name": "Runner Engineer"
    }
    await client.post("/api/v1/auth/register", json=reg_payload)
    
    # Login
    login_response = await client.post(
        "/api/v1/auth/login", 
        data={"username": "runner@orka.ai", "password": "runnerpassword"}
    )
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Fetch profile to retrieve default project ID
    profile_response = await client.get("/api/v1/auth/me", headers=headers)
    profile = profile_response.json()
    project_id = profile["organizations"][0]["projects"][0]["id"]
    
    # 2. Trigger Goal Run (Slice 1 Kernel Run)
    goal_payload = {"goal": "Check server uptime"}
    run_response = await client.post(
        f"/api/v1/runs/?project_id={project_id}", 
        json=goal_payload, 
        headers=headers
    )
    assert run_response.status_code == 201
    run_data = run_response.json()
    assert run_data["goal"] == "Check server uptime"
    assert run_data["status"] == "pending"
    run_id = run_data["id"]
    
    # 3. Retrieve events list immediately (should contain WorkflowCreated)
    events_response = await client.get(f"/api/v1/runs/{run_id}/events", headers=headers)
    assert events_response.status_code == 200
    events = events_response.json()
    assert len(events) >= 1
    assert events[0]["event_type"] == "WorkflowCreated"
    
    # 4. Wait for background task simulation execution (Slice 1 runs 3-4s total)
    # We sleep 5 seconds in the test to ensure background tasks complete
    await asyncio.sleep(5)
    
    # Retrieve details again (should now be completed)
    details_response = await client.get(f"/api/v1/runs/{run_id}", headers=headers)
    assert details_response.status_code == 200
    details = details_response.json()
    assert details["status"] == "completed"
    assert details["cost_usd"] > 0
    assert details["duration_seconds"] > 0
    assert details["compiled_dsl"] is not None
    assert details["compiled_dsl"]["tasks"][0]["capability"] == "execute_shell"
    
    # Verify final event trace lists all step logs
    events_final_response = await client.get(f"/api/v1/runs/{run_id}/events", headers=headers)
    final_events = events_final_response.json()
    event_types = [e["event_type"] for e in final_events]
    
    assert "CompilationStarted" in event_types
    assert "CompilationCompleted" in event_types
    assert "TaskExecuted" in event_types
    assert "WorkflowCompleted" in event_types

@pytest.mark.asyncio
async def test_simulate_endpoint(client: AsyncClient):
    reg_payload = {
        "email": "simulator@orka.ai",
        "password": "simpassword",
        "full_name": "Sim Engineer"
    }
    await client.post("/api/v1/auth/register", json=reg_payload)
    login_response = await client.post(
        "/api/v1/auth/login",
        data={"username": "simulator@orka.ai", "password": "simpassword"}
    )
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Simulate pipeline goal
    res = await client.post(
        "/api/v1/runs/simulate",
        json={"goal": "Deploy microservice container to k8s cluster"},
        headers=headers
    )
    assert res.status_code == 200
    data = res.json()
    assert data["version"] == "orka/v1alpha1"
    assert data["simulation"] is not None
    assert "critical_path" in data["simulation"]
    assert "risk_score" in data["simulation"]
    assert "yaml_dsl" in data
