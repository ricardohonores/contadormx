"""E2E: Calculadoras fiscales contra Docker."""


class TestISRE2E:
    def test_isr_resico_1pct(self, api):
        resp = api.post("/calc/isr/persona-fisica", json={
            "ingreso_mensual": 25000,
            "regimen": "626",
            "periodo": "mensual",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["resultado"]["regimen_usado"] == "resico"
        assert data["resultado"]["isr_a_pagar"] == 250.0
        assert data["resultado"]["tasa_efectiva"] == 1.0

    def test_isr_resico_2_5pct(self, api):
        resp = api.post("/calc/isr/persona-fisica", json={
            "ingreso_mensual": 250000,
            "regimen": "626",
            "periodo": "mensual",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["resultado"]["tasa_efectiva"] == 2.5
        assert data["resultado"]["isr_a_pagar"] == 6250.0

    def test_isr_general_con_deducciones(self, api):
        resp = api.post("/calc/isr/persona-fisica", json={
            "ingreso_mensual": 45000,
            "regimen": "612",
            "periodo": "mensual",
            "deducciones_autorizadas": 10000,
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["resultado"]["regimen_usado"] == "general"
        assert data["resultado"]["ingreso_gravable"] == 35000.0
        assert data["resultado"]["isr_a_pagar"] > 0

    def test_isr_sueldos_con_subsidio(self, api):
        resp = api.post("/calc/isr/persona-fisica", json={
            "ingreso_mensual": 5000,
            "regimen": "605",
            "periodo": "mensual",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["resultado"]["regimen_usado"] == "sueldos_salarios"
        assert data["resultado"]["subsidio_empleo"] > 0

    def test_isr_arrendamiento(self, api):
        resp = api.post("/calc/isr/persona-fisica", json={
            "ingreso_mensual": 20000,
            "regimen": "606",
            "periodo": "mensual",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["resultado"]["regimen_usado"] == "arrendamiento"
        # Deduccion ciega 35%: gravable = 13,000
        assert data["resultado"]["ingreso_gravable"] == 13000.0

    def test_isr_tables(self, api):
        resp = api.get("/calc/isr/tables")
        assert resp.status_code == 200
        data = resp.json()
        assert data["year"] == 2026
        assert data["factor_actualizacion"] == 1.1321
        assert len(data["isr_mensual"]) == 11
        assert len(data["resico_mensual"]) == 5
        # Verificar primer rango ISR
        assert data["isr_mensual"][0]["porcentaje_excedente"] == 1.92
        # Verificar tasa maxima
        assert data["isr_mensual"][-1]["porcentaje_excedente"] == 35.0

    def test_isr_missing_fields(self, api):
        resp = api.post("/calc/isr/persona-fisica", json={})
        assert resp.status_code == 422


class TestIVAE2E:
    def test_iva_gravada_16pct(self, api):
        resp = api.post("/calc/iva", json={
            "monto_operacion": 100000,
            "tipo_operacion": "gravada",
            "iva_acreditable": 5000,
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["tasa_aplicada"] == 16.0
        assert data["iva_trasladado"] == 16000.0
        assert data["iva_a_pagar"] == 11000.0
        assert data["monto_total_con_iva"] == 116000.0

    def test_iva_tasa_cero_saldo_favor(self, api):
        resp = api.post("/calc/iva", json={
            "monto_operacion": 50000,
            "tipo_operacion": "tasa_cero",
            "iva_acreditable": 3000,
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["iva_trasladado"] == 0.0
        assert data["iva_a_pagar"] == -3000.0

    def test_iva_exenta(self, api):
        resp = api.post("/calc/iva", json={
            "monto_operacion": 80000,
            "tipo_operacion": "exenta",
            "iva_acreditable": 0,
        })
        assert resp.status_code == 200
        assert resp.json()["tasa_aplicada"] == 0.0

    def test_iva_zona_fronteriza_8pct(self, api):
        resp = api.post("/calc/iva", json={
            "monto_operacion": 100000,
            "tipo_operacion": "gravada",
            "iva_acreditable": 0,
            "zona_fronteriza": True,
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["tasa_aplicada"] == 8.0
        assert data["iva_trasladado"] == 8000.0


class TestIMSSE2E:
    def test_imss_basico(self, api):
        resp = api.post("/calc/imss", json={
            "salario_base_cotizacion": 500,
            "num_trabajadores": 1,
            "riesgo_trabajo": "clase_II",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["cuota_patronal_mensual"] > 0
        assert data["cuota_obrera_mensual"] > 0
        assert data["total_mensual"] > data["cuota_patronal_mensual"]
        assert "desglose_ramos" in data
        assert len(data["desglose_ramos"]) == 10

    def test_imss_multiples_trabajadores(self, api):
        r1 = api.post("/calc/imss", json={
            "salario_base_cotizacion": 500,
            "num_trabajadores": 1,
            "riesgo_trabajo": "clase_II",
        }).json()
        r5 = api.post("/calc/imss", json={
            "salario_base_cotizacion": 500,
            "num_trabajadores": 5,
            "riesgo_trabajo": "clase_II",
        }).json()
        assert abs(r5["total_mensual"] - r1["total_mensual"] * 5) < 1.0

    def test_imss_clases_riesgo(self, api):
        """Clase V debe ser mas cara que clase I."""
        r1 = api.post("/calc/imss", json={
            "salario_base_cotizacion": 500,
            "num_trabajadores": 1,
            "riesgo_trabajo": "clase_I",
        }).json()
        r5 = api.post("/calc/imss", json={
            "salario_base_cotizacion": 500,
            "num_trabajadores": 1,
            "riesgo_trabajo": "clase_V",
        }).json()
        assert r5["cuota_patronal_mensual"] > r1["cuota_patronal_mensual"]


class TestCompareRegimesE2E:
    def test_compare_regimes(self, api):
        resp = api.post("/calc/compare-regimes", json={
            "ingreso_anual_estimado": 500000,
            "tipo_persona": "fisica",
            "gastos_deducibles_estimados": 100000,
        })
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["comparaciones"]) >= 2
        assert data["recomendacion"] != ""
        assert data["ahorro_estimado"] >= 0
        # Verificar estructura de cada comparacion
        for comp in data["comparaciones"]:
            assert "regimen" in comp
            assert "clave_sat" in comp
            assert "isr_estimado_anual" in comp
            assert "tasa_efectiva" in comp
            assert "ventajas" in comp
            assert "elegible" in comp

    def test_compare_ingresos_altos_excluye_resico(self, api):
        """$5M anuales: RESICO no deberia ser elegible."""
        resp = api.post("/calc/compare-regimes", json={
            "ingreso_anual_estimado": 5000000,
            "tipo_persona": "fisica",
            "gastos_deducibles_estimados": 1000000,
        })
        assert resp.status_code == 200
        data = resp.json()
        resico = [c for c in data["comparaciones"] if c["clave_sat"] == "626"]
        if resico:
            assert resico[0]["elegible"] is False
