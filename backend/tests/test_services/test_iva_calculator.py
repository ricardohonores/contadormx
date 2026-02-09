"""
Tests unitarios para el servicio de calculo IVA.
"""

from services.iva_calculator import calcular_iva


class TestIVA:
    def test_iva_gravada_16_pct(self):
        """Operacion gravada al 16%."""
        r = calcular_iva(100_000, "gravada")
        assert r["tasa_aplicada"] == 16.0
        assert r["iva_trasladado"] == 16_000.0
        assert r["monto_total_con_iva"] == 116_000.0

    def test_iva_con_acreditable(self):
        """IVA trasladado menos acreditable."""
        r = calcular_iva(100_000, "gravada", iva_acreditable=5_000)
        assert r["iva_a_pagar"] == 11_000.0

    def test_iva_tasa_cero(self):
        """Tasa 0%: IVA trasladado = 0, puede haber saldo a favor."""
        r = calcular_iva(50_000, "tasa_cero", iva_acreditable=3_000)
        assert r["iva_trasladado"] == 0.0
        assert r["iva_a_pagar"] == -3_000.0
        assert r["monto_total_con_iva"] == 50_000.0

    def test_iva_exenta(self):
        """Operacion exenta: sin IVA, sin derecho a acreditar."""
        r = calcular_iva(80_000, "exenta")
        assert r["tasa_aplicada"] == 0.0
        assert r["iva_trasladado"] == 0.0
        assert r["monto_total_con_iva"] == 80_000.0

    def test_iva_zona_fronteriza(self):
        """Zona fronteriza: tasa 8%."""
        r = calcular_iva(100_000, "gravada", zona_fronteriza=True)
        assert r["tasa_aplicada"] == 8.0
        assert r["iva_trasladado"] == 8_000.0

    def test_iva_saldo_a_favor(self):
        """Acreditable > trasladado genera saldo a favor."""
        r = calcular_iva(10_000, "gravada", iva_acreditable=5_000)
        assert r["iva_a_pagar"] == -3_400.0
        assert any("Saldo a favor" in n for n in r["notas"])

    def test_iva_monto_cero(self):
        """Operacion con monto cero."""
        r = calcular_iva(0, "gravada")
        assert r["iva_trasladado"] == 0.0
        assert r["iva_a_pagar"] == 0.0
