import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_user_registration_and_login(client: AsyncClient):
    # 1. Test Registration
    reg_payload = {
        "email": "tester@orka.ai",
        "password": "securepassword123",
        "full_name": "Test Engineer"
    }
    
    response = await client.post("/api/v1/auth/register", json=reg_payload)
    assert response.status_code == 201
    reg_data = response.json()
    assert reg_data["email"] == "tester@orka.ai"
    assert reg_data["full_name"] == "Test Engineer"
    assert "id" in reg_data
    
    # 2. Test Login
    login_payload = {
        "username": "tester@orka.ai",
        "password": "securepassword123"
    }
    response = await client.post("/api/v1/auth/login", data=login_payload)
    assert response.status_code == 200
    token_data = response.json()
    assert token_data["token_type"] == "bearer"
    assert "access_token" in token_data
    
    # 3. Test Profile (/auth/me) with token authentication
    headers = {"Authorization": f"Bearer {token_data['access_token']}"}
    response = await client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 200
    profile_data = response.json()
    
    assert profile_data["email"] == "tester@orka.ai"
    assert profile_data["full_name"] == "Test Engineer"
    
    # Assert default organization and project were auto-provisioned
    assert len(profile_data["organizations"]) == 1
    org = profile_data["organizations"][0]
    assert org["name"] == "Test's Organization"
    assert org["role"] == "owner"
    assert len(org["projects"]) == 1
    assert org["projects"][0]["name"] == "Default Project"
