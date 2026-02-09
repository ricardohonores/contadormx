"""E2E: Flujo completo de autenticacion."""

import httpx


class TestAuthFlowE2E:
    def test_register_new_user(self, api):
        """Registro con email unico."""
        import uuid
        unique = str(uuid.uuid4())[:8]
        resp = api.post("/auth/register", json={
            "email": f"e2e_{unique}@test.com",
            "password": "secure_password_123",
            "nombre": "Test User",
            "tipo_persona": "fisica",
            "regimen_fiscal": "612",
        })
        assert resp.status_code == 201
        data = resp.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        assert data["expires_in"] == 1800

    def test_register_duplicate_email_fails(self, api, auth_token):
        """No se puede registrar con email duplicado."""
        resp = api.post("/auth/register", json={
            "email": "e2e_test@contadormx.com",
            "password": "another_password",
            "nombre": "Duplicate",
            "tipo_persona": "fisica",
            "regimen_fiscal": "626",
        })
        assert resp.status_code == 409

    def test_login_success(self, api):
        resp = api.post("/auth/login", json={
            "email": "e2e_test@contadormx.com",
            "password": "e2e_test_password_2026!",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert "refresh_token" in data

    def test_login_wrong_password(self, api):
        resp = api.post("/auth/login", json={
            "email": "e2e_test@contadormx.com",
            "password": "wrong_password",
        })
        assert resp.status_code == 401

    def test_login_nonexistent_email(self, api):
        resp = api.post("/auth/login", json={
            "email": "nonexistent@example.com",
            "password": "any_password",
        })
        assert resp.status_code == 401

    def test_get_profile_authenticated(self, api, auth_headers):
        resp = api.get("/auth/me", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["email"] == "e2e_test@contadormx.com"
        assert data["nombre"] == "E2E Test User"
        assert data["tipo_persona"] == "fisica"
        assert data["regimen_fiscal"] == "626"
        assert data["role"] == "user"

    def test_get_profile_no_token(self, api):
        resp = api.get("/auth/me")
        assert resp.status_code == 403

    def test_get_profile_invalid_token(self, api):
        resp = api.get("/auth/me", headers={
            "Authorization": "Bearer invalid.token.here"
        })
        assert resp.status_code == 401

    def test_refresh_token(self, api):
        """Flujo completo: login -> refresh -> usar nuevo token."""
        # Login
        login_resp = api.post("/auth/login", json={
            "email": "e2e_test@contadormx.com",
            "password": "e2e_test_password_2026!",
        })
        refresh_token = login_resp.json()["refresh_token"]

        # Refresh
        refresh_resp = api.post("/auth/refresh", json={
            "refresh_token": refresh_token,
        })
        assert refresh_resp.status_code == 200
        new_data = refresh_resp.json()
        assert "access_token" in new_data
        assert "refresh_token" in new_data

        # Usar nuevo token para acceder a /auth/me
        me_resp = api.get("/auth/me", headers={
            "Authorization": f"Bearer {new_data['access_token']}"
        })
        assert me_resp.status_code == 200
        assert me_resp.json()["email"] == "e2e_test@contadormx.com"

    def test_refresh_with_invalid_token(self, api):
        resp = api.post("/auth/refresh", json={
            "refresh_token": "invalid.refresh.token",
        })
        assert resp.status_code == 401

    def test_register_validation_email(self, api):
        """Email invalido rechazado."""
        resp = api.post("/auth/register", json={
            "email": "not-an-email",
            "password": "password123",
            "nombre": "Test",
            "tipo_persona": "fisica",
            "regimen_fiscal": "626",
        })
        assert resp.status_code == 422
