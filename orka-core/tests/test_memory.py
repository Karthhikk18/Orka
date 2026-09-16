import uuid
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_memory_endpoints(client: AsyncClient):
    run_id = f"run_test_{uuid.uuid4().hex[:8]}"
    # 1. Register and login
    reg_payload = {
        "email": "mem_user@orka.ai",
        "password": "mempassword123",
        "full_name": "Memory Architect"
    }
    await client.post("/api/v1/auth/register", json=reg_payload)
    login_resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "mem_user@orka.ai", "password": "mempassword123"}
    )
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Test Semantic Indexing
    idx_resp = await client.post(
        "/api/v1/memory/semantic/index",
        json={
            "doc_id": "doc_sec_01",
            "content": "Kubernetes network policy egress ingress rules for tenant isolation",
            "metadata": {"type": "k8s_security", "author": "devops"}
        },
        headers=headers
    )
    assert idx_resp.status_code == 200
    idx_data = idx_resp.json()
    assert idx_data["doc_id"] == "doc_sec_01"
    assert idx_data["vector_dimensions"] == 128

    # 3. Test Semantic Vector Search
    search_resp = await client.post(
        "/api/v1/memory/semantic/search",
        json={
            "query_text": "kubernetes network policy isolation",
            "limit": 2
        },
        headers=headers
    )
    assert search_resp.status_code == 200
    search_data = search_resp.json()
    assert search_data["results_count"] >= 1
    assert search_data["results"][0]["doc_id"] == "doc_sec_01"
    assert search_data["results"][0]["similarity_score"] > 0.3

    # 4. Test Remember Workflow (Multi-Tier)
    rem_resp = await client.post(
        "/api/v1/memory/remember",
        json={
            "run_id": run_id,
            "goal": "Deploy secure ingress controller",
            "tasks": [
                {"id": "t1", "name": "Compile Ingress Manifests", "capability": "compile", "depends_on": []},
                {"id": "t2", "name": "Apply K8s Manifests", "capability": "deploy", "depends_on": ["t1"]}
            ],
            "results": [
                {"task_id": "t1", "status_code": 0, "duration_sec": 1.1, "stdout": "Ingress YAML rendered."},
                {"task_id": "t2", "status_code": 0, "duration_sec": 2.4, "stdout": "Cluster ingress created."}
            ],
            "status": "completed",
            "cost_usd": 0.005,
            "duration_sec": 3.5
        },
        headers=headers
    )
    assert rem_resp.status_code == 200
    rem_data = rem_resp.json()
    assert rem_data["run_id"] == run_id
    assert rem_data["tasks_indexed"] == 2

    # 5. Test Graph Lineage
    graph_resp = await client.get(f"/api/v1/memory/graph/{run_id}", headers=headers)
    assert graph_resp.status_code == 200
    graph_data = graph_resp.json()
    assert graph_data["nodes_count"] >= 3

    # 6. Test Graph ASCII
    ascii_resp = await client.get(f"/api/v1/memory/graph/{run_id}/ascii", headers=headers)
    assert ascii_resp.status_code == 200
    assert "ascii_tree" in ascii_resp.json()

    # 7. Test Session Memory
    sess_resp = await client.get(f"/api/v1/memory/session/{run_id}", headers=headers)
    assert sess_resp.status_code == 200
    sess_data = sess_resp.json()
    assert "summary" in sess_data["state"]

    # 8. Test Unified Snapshot
    snap_resp = await client.get(f"/api/v1/memory/snapshot/{run_id}", headers=headers)
    assert snap_resp.status_code == 200
    snap_data = snap_resp.json()
    assert "snapshot" in snap_data
    assert snap_data["snapshot"]["session"] is not None
    assert len(snap_data["snapshot"]["relational_records"]) == 2
