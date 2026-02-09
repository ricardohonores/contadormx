import pytest
from fastapi.testclient import TestClient

from app import app


@pytest.fixture
def client():
    """Cliente de test para FastAPI."""
    return TestClient(app)


@pytest.fixture
def auth_headers(client):
    """Headers con JWT token de un usuario de prueba."""
    # Registrar usuario de prueba
    response = client.post(
        "/auth/register",
        json={
            "email": "test@contadormx.com",
            "password": "test_password_123",
            "nombre": "Usuario Test",
            "tipo_persona": "fisica",
            "regimen_fiscal": "626",
        },
    )
    if response.status_code == 201:
        token = response.json()["access_token"]
    else:
        # Si ya existe, hacer login
        response = client.post(
            "/auth/login",
            json={
                "email": "test@contadormx.com",
                "password": "test_password_123",
            },
        )
        token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}
