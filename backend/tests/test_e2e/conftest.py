"""
Fixtures para tests end-to-end contra Docker.

Estos tests requieren que los contenedores esten corriendo:
    docker-compose up -d postgres redis backend frontend
"""

import redis
import pytest
import httpx

BASE_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:80"
REDIS_HOST = "localhost"
REDIS_PORT = 6379

# Usuario de prueba unico por sesion de tests
TEST_EMAIL = "e2e_test@contadormx.com"
TEST_PASSWORD = "e2e_test_password_2026!"
TEST_NOMBRE = "E2E Test User"


@pytest.fixture(scope="session")
def api():
    """Cliente HTTP para el backend directo (puerto 8000)."""
    with httpx.Client(base_url=BASE_URL, timeout=30.0) as client:
        yield client


@pytest.fixture(scope="session")
def frontend_api():
    """Cliente HTTP via proxy Nginx (puerto 80)."""
    with httpx.Client(base_url=FRONTEND_URL, timeout=30.0) as client:
        yield client


@pytest.fixture(scope="session")
def auth_token(api):
    """Registra o logea un usuario y retorna el access_token."""
    # Intentar registrar
    resp = api.post("/auth/register", json={
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD,
        "nombre": TEST_NOMBRE,
        "tipo_persona": "fisica",
        "regimen_fiscal": "626",
    })

    if resp.status_code == 201:
        return resp.json()["access_token"]

    # Si ya existe, hacer login
    resp = api.post("/auth/login", json={
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD,
    })
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    return resp.json()["access_token"]


@pytest.fixture(scope="session")
def auth_headers(auth_token):
    """Headers con JWT token."""
    return {"Authorization": f"Bearer {auth_token}"}


@pytest.fixture(autouse=True)
def clean_rate_limits():
    """Limpia rate limit keys en Redis antes de cada test."""
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)
    for key in r.scan_iter("rl:*"):
        r.delete(key)
    yield
    r.close()
