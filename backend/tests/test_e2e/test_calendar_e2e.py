"""E2E: Calendario fiscal y recordatorios."""

from datetime import date, timedelta


class TestCalendarE2E:
    def test_events_all_2026(self, api):
        resp = api.get("/calendar/events", params={"year": 2026})
        assert resp.status_code == 200
        data = resp.json()
        assert data["year"] == 2026
        assert data["total_eventos"] > 0

    def test_events_february_2026(self, api):
        resp = api.get("/calendar/events", params={"year": 2026, "month": 2})
        assert resp.status_code == 200
        data = resp.json()
        assert data["month"] == 2
        assert data["total_eventos"] > 0
        # Todas las fechas deben ser de febrero
        for evento in data["eventos"]:
            assert evento["fecha_limite"].startswith("2026-02")

    def test_events_by_month_path(self, api):
        resp = api.get("/calendar/events/2026/3")
        assert resp.status_code == 200
        data = resp.json()
        assert data["year"] == 2026
        assert data["month"] == 3
        assert data["total_eventos"] > 0

    def test_events_filter_regimen(self, api):
        resp = api.get("/calendar/events", params={
            "year": 2026,
            "regimen": "626",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_eventos"] > 0

    def test_events_invalid_month(self, api):
        resp = api.get("/calendar/events/2026/13")
        assert resp.status_code == 400

    def test_upcoming_events(self, api):
        resp = api.get("/calendar/upcoming", params={"days": 90})
        assert resp.status_code == 200
        data = resp.json()
        assert data["dias_consultados"] == 90
        # Verificar que los eventos estan dentro del rango
        today = date.today()
        limit = today + timedelta(days=90)
        for evento in data["eventos"]:
            fecha = date.fromisoformat(evento["fecha_limite"])
            assert today <= fecha <= limit

    def test_upcoming_default_30_days(self, api):
        resp = api.get("/calendar/upcoming")
        assert resp.status_code == 200
        data = resp.json()
        assert data["dias_consultados"] == 30

    def test_create_reminder_authenticated(self, api, auth_headers):
        resp = api.post("/calendar/reminders", headers=auth_headers, json={
            "titulo": "Pagar ISR mensual",
            "descripcion": "Declaracion provisional enero 2026",
            "fecha": "2026-02-17",
            "dias_anticipacion": 3,
            "repetir": "mensual",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["titulo"] == "Pagar ISR mensual"
        assert data["dias_anticipacion"] == 3

    def test_create_reminder_unauthenticated(self, api):
        resp = api.post("/calendar/reminders", json={
            "titulo": "Test",
            "fecha": "2026-03-17",
        })
        assert resp.status_code == 403

    def test_list_reminders_authenticated(self, api, auth_headers):
        resp = api.get("/calendar/reminders", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert data[0]["titulo"] == "Pagar ISR mensual"


class TestCalendarDataIntegrity:
    def test_12_monthly_declarations(self, api):
        """Debe haber 12 declaraciones mensuales en 2026."""
        resp = api.get("/calendar/events", params={"year": 2026})
        data = resp.json()
        mensuales = [e for e in data["eventos"] if e["tipo"] == "declaracion_mensual"]
        assert len(mensuales) == 12

    def test_annual_declarations_exist(self, api):
        """Declaraciones anuales PF (abril) y PM (marzo)."""
        resp = api.get("/calendar/events", params={"year": 2026})
        data = resp.json()
        anuales = [e for e in data["eventos"] if e["tipo"] == "declaracion_anual"]
        assert len(anuales) >= 2
        # PF en abril
        pf_abril = [e for e in anuales if "fisicas" in e["titulo"].lower()]
        assert len(pf_abril) >= 1
        assert pf_abril[0]["fecha_limite"].startswith("2026-04")

    def test_imss_payments_monthly(self, api):
        """12 pagos IMSS en el ano."""
        resp = api.get("/calendar/events", params={"year": 2026})
        data = resp.json()
        imss = [e for e in data["eventos"] if e["tipo"] == "pago_imss"]
        assert len(imss) == 12
