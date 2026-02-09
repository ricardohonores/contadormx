"""
Tests unitarios para el servicio de calendario fiscal.
"""

from datetime import date

from services.fiscal_calendar import get_fiscal_events, get_upcoming_events


class TestFiscalEvents:
    def test_eventos_2026_no_vacios(self):
        eventos = get_fiscal_events(2026)
        assert len(eventos) > 0

    def test_eventos_ordenados_por_fecha(self):
        eventos = get_fiscal_events(2026)
        fechas = [e["fecha_limite"] for e in eventos]
        assert fechas == sorted(fechas)

    def test_filtro_por_mes(self):
        """Filtrar por mes retorna solo eventos de ese mes."""
        eventos = get_fiscal_events(2026, month=3)
        for e in eventos:
            assert e["fecha_limite"].month == 3

    def test_12_declaraciones_mensuales(self):
        """Hay 12 declaraciones mensuales en el ano."""
        eventos = get_fiscal_events(2026)
        decl_mensuales = [e for e in eventos if e["tipo"] == "declaracion_mensual"]
        assert len(decl_mensuales) == 12

    def test_declaraciones_anuales_presentes(self):
        """Hay declaraciones anuales (PF en abril, PM en marzo)."""
        eventos = get_fiscal_events(2026)
        decl_anuales = [e for e in eventos if e["tipo"] == "declaracion_anual"]
        assert len(decl_anuales) >= 2

    def test_pagos_imss_presentes(self):
        eventos = get_fiscal_events(2026)
        pagos_imss = [e for e in eventos if e["tipo"] == "pago_imss"]
        assert len(pagos_imss) == 12

    def test_eventos_tienen_campos_requeridos(self):
        eventos = get_fiscal_events(2026)
        for e in eventos:
            assert "id" in e
            assert "titulo" in e
            assert "fecha_limite" in e
            assert "tipo" in e

    def test_filtro_regimen_resico(self):
        """Filtrar por RESICO (626) incluye declaraciones mensuales."""
        eventos = get_fiscal_events(2026, regimen="626")
        assert len(eventos) > 0


class TestUpcomingEvents:
    def test_upcoming_retorna_lista(self):
        eventos = get_upcoming_events(30)
        assert isinstance(eventos, list)

    def test_upcoming_dentro_de_rango(self):
        today = date.today()
        eventos = get_upcoming_events(30)
        for e in eventos:
            delta = (e["fecha_limite"] - today).days
            assert 0 <= delta <= 30
