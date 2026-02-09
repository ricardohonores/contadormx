"""E2E: Health y conectividad basica."""


class TestHealthE2E:
    def test_root_endpoint(self, api):
        resp = api.get("/")
        assert resp.status_code == 200
        data = resp.json()
        assert data["service"] == "ContadorMX"
        assert data["version"] == "1.0.0"
        assert data["docs"] == "/docs"

    def test_health_endpoint(self, api):
        resp = api.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "healthy"
        assert data["database"] == "healthy"
        assert "timestamp" in data

    def test_swagger_docs_accessible(self, api):
        resp = api.get("/docs")
        assert resp.status_code == 200

    def test_openapi_json(self, api):
        resp = api.get("/openapi.json")
        assert resp.status_code == 200
        data = resp.json()
        assert "paths" in data
        assert "/health" in data["paths"]


class TestNginxProxyE2E:
    def test_frontend_serves_html(self, frontend_api):
        resp = frontend_api.get("/")
        assert resp.status_code == 200
        assert "ContadorMX" in resp.text

    def test_proxy_to_backend(self, frontend_api):
        resp = frontend_api.get("/api/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["service"] == "ContadorMX"
        assert data["database"] == "healthy"

    def test_proxy_calculator(self, frontend_api):
        resp = frontend_api.post("/api/calc/iva", json={
            "monto_operacion": 1000,
            "tipo_operacion": "gravada",
            "iva_acreditable": 0,
        })
        assert resp.status_code == 200
        assert resp.json()["iva_trasladado"] == 160.0
