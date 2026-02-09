"""
Tests unitarios para el servicio de calculo de cuotas IMSS 2026.
"""

from services.imss_calculator import calcular_cuotas_imss


class TestIMSS:
    def test_cuotas_basicas(self):
        """SBC $500 diarios, 1 trabajador, clase II."""
        r = calcular_cuotas_imss(500, 1, "clase_II")
        assert r["cuota_patronal_mensual"] > 0
        assert r["cuota_obrera_mensual"] > 0
        assert r["total_mensual"] > r["cuota_patronal_mensual"]
        assert r["num_trabajadores"] == 1

    def test_desglose_7_ramos(self):
        """El desglose debe incluir los 7 ramos de seguro + INFONAVIT."""
        r = calcular_cuotas_imss(500, 1, "clase_II")
        desglose = r["desglose_ramos"]
        assert "Riesgo de Trabajo" in desglose
        assert "Enfermedades y Maternidad (patron)" in desglose
        assert "Enfermedades y Maternidad (obrero)" in desglose
        assert "Invalidez y Vida (patron)" in desglose
        assert "Invalidez y Vida (obrero)" in desglose
        assert "Guarderias" in desglose
        assert "Retiro (SAR)" in desglose
        assert "Cesantia y Vejez (patron)" in desglose
        assert "Cesantia y Vejez (obrero)" in desglose
        assert "INFONAVIT" in desglose

    def test_multiples_trabajadores(self):
        """N trabajadores multiplica cuotas."""
        r1 = calcular_cuotas_imss(500, 1, "clase_II")
        r5 = calcular_cuotas_imss(500, 5, "clase_II")
        assert abs(r5["cuota_patronal_mensual"] - r1["cuota_patronal_mensual"] * 5) < 0.1

    def test_tope_sbc(self):
        """SBC superiores al tope se topan."""
        r = calcular_cuotas_imss(10_000, 1, "clase_II")
        assert r["tope_sbc_aplicado"] is True
        assert r["sbc_diario_usado"] < 10_000

    def test_clase_riesgo_1(self):
        """Clase I tiene tasa RT mas baja."""
        r1 = calcular_cuotas_imss(500, 1, "clase_I")
        r5 = calcular_cuotas_imss(500, 1, "clase_V")
        assert r1["tasa_rt"] < r5["tasa_rt"]
        assert r1["cuota_patronal_mensual"] < r5["cuota_patronal_mensual"]

    def test_patron_paga_mas_que_obrero(self):
        """La cuota patronal siempre es mayor que la obrera."""
        r = calcular_cuotas_imss(500, 1, "clase_III")
        assert r["cuota_patronal_mensual"] > r["cuota_obrera_mensual"]

    def test_salario_minimo(self):
        """Calculo con salario minimo."""
        r = calcular_cuotas_imss(278.80, 1, "clase_I")
        assert r["cuota_patronal_mensual"] > 0
        assert r["tope_sbc_aplicado"] is False
