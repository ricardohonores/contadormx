"""E2E: Rate limiting con Redis."""

import redis
import pytest


REDIS_HOST = "localhost"
REDIS_PORT = 6379


@pytest.fixture(autouse=True)
def clean_rate_limits():
    """Limpia rate limits en Redis antes y despues de cada test."""
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)
    for key in r.scan_iter("rl:*"):
        r.delete(key)
    yield
    for key in r.scan_iter("rl:*"):
        r.delete(key)
    r.close()


class TestRateLimitAuth:
    def test_login_rate_limit_429(self, api):
        """Login: 6ta solicitud retorna 429 (limite 5/5min)."""
        for i in range(5):
            resp = api.post("/auth/login", json={
                "email": f"rl_{i}@test.com",
                "password": "wrong",
            })
            assert resp.status_code in (200, 401), (
                f"Request {i+1} inesperado: {resp.status_code}"
            )

        resp = api.post("/auth/login", json={
            "email": "rl_extra@test.com",
            "password": "wrong",
        })
        assert resp.status_code == 429

    def test_register_rate_limit_429(self, api):
        """Register: 4ta solicitud retorna 429 (limite 3/hora)."""
        import uuid
        for i in range(3):
            unique = str(uuid.uuid4())[:8]
            resp = api.post("/auth/register", json={
                "email": f"rl_reg_{unique}@test.com",
                "password": "password123",
                "nombre": "Rate Test",
                "tipo_persona": "fisica",
                "regimen_fiscal": "626",
            })
            assert resp.status_code in (201, 409), (
                f"Request {i+1} inesperado: {resp.status_code}"
            )

        resp = api.post("/auth/register", json={
            "email": "rl_reg_blocked@test.com",
            "password": "password123",
            "nombre": "Blocked",
            "tipo_persona": "fisica",
            "regimen_fiscal": "626",
        })
        assert resp.status_code == 429


class TestRateLimitResponse:
    def test_429_json_format(self, api):
        """Respuesta 429 tiene formato JSON con detail y retry_after."""
        for i in range(6):
            api.post("/auth/login", json={
                "email": f"fmt_{i}@test.com",
                "password": "wrong",
            })

        resp = api.post("/auth/login", json={
            "email": "fmt_extra@test.com",
            "password": "wrong",
        })
        assert resp.status_code == 429
        data = resp.json()
        assert "detail" in data
        assert "retry_after" in data
        assert data["retry_after"] > 0

    def test_429_detail_message(self, api):
        """El mensaje de 429 esta en espanol."""
        for i in range(6):
            api.post("/auth/login", json={
                "email": f"msg_{i}@test.com",
                "password": "wrong",
            })

        resp = api.post("/auth/login", json={
            "email": "msg_extra@test.com",
            "password": "wrong",
        })
        assert resp.status_code == 429
        assert "solicitudes" in resp.json()["detail"].lower()


class TestRateLimitExemptions:
    def test_health_exempt(self, api):
        """Health check no tiene rate limit."""
        for _ in range(70):
            resp = api.get("/health")
            assert resp.status_code == 200

    def test_root_exempt(self, api):
        """Root endpoint no tiene rate limit."""
        for _ in range(70):
            resp = api.get("/")
            assert resp.status_code == 200


class TestRateLimitDefaults:
    def test_calculator_allows_30_requests(self, api):
        """Calculadoras permiten al menos 30 req/min (default 60)."""
        for i in range(30):
            resp = api.post("/calc/iva", json={
                "monto_operacion": 10000,
            })
            assert resp.status_code == 200, (
                f"Request {i+1} bloqueada: {resp.status_code}"
            )

    def test_calendar_allows_30_requests(self, api):
        """Calendario permite al menos 30 req/min."""
        for i in range(30):
            resp = api.get("/calendar/events", params={"year": 2026})
            assert resp.status_code == 200, (
                f"Request {i+1} bloqueada: {resp.status_code}"
            )

    def test_default_limit_triggers_at_61(self, api):
        """Default 60/min bloquea en la solicitud 61."""
        for i in range(60):
            resp = api.get("/calendar/events", params={"year": 2026})
            assert resp.status_code == 200, (
                f"Request {i+1} bloqueada: {resp.status_code}"
            )

        resp = api.get("/calendar/events", params={"year": 2026})
        assert resp.status_code == 429


class TestRateLimitRedisKeys:
    def test_keys_created_in_redis(self, api):
        """Verifica que las keys de rate limit se crean en Redis."""
        r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)

        api.post("/auth/login", json={
            "email": "key_test@test.com",
            "password": "wrong",
        })

        keys = list(r.scan_iter("rl:*"))
        assert len(keys) > 0

        # La key debe contener el path del endpoint
        key_strs = [k.decode() for k in keys]
        assert any("/auth/login" in k for k in key_strs)
        r.close()

    def test_keys_have_ttl(self, api):
        """Las keys tienen TTL configurado."""
        r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)

        api.post("/auth/login", json={
            "email": "ttl_test@test.com",
            "password": "wrong",
        })

        for key in r.scan_iter("rl:*POST:/auth/login"):
            ttl = r.ttl(key)
            assert ttl > 0
            assert ttl <= 300  # 5 minutos
        r.close()
