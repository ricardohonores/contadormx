def test_isr_resico(client):
    """ISR RESICO: $25,000 mensuales deberia dar 1% = $250."""
    response = client.post(
        "/calc/isr/persona-fisica",
        json={
            "ingreso_mensual": 25000,
            "regimen": "626",
            "periodo": "mensual",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["resultado"]["regimen_usado"] == "resico"
    assert data["resultado"]["isr_a_pagar"] == 250.0
    assert data["resultado"]["tasa_efectiva"] == 1.0


def test_isr_resico_rango_alto(client):
    """ISR RESICO: $200,000 mensuales deberia dar 2%."""
    response = client.post(
        "/calc/isr/persona-fisica",
        json={
            "ingreso_mensual": 200000,
            "regimen": "626",
            "periodo": "mensual",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["resultado"]["tasa_efectiva"] == 2.0
    assert data["resultado"]["isr_a_pagar"] == 4000.0


def test_isr_general(client):
    """ISR general: $45,000 mensuales con deducciones."""
    response = client.post(
        "/calc/isr/persona-fisica",
        json={
            "ingreso_mensual": 45000,
            "regimen": "612",
            "periodo": "mensual",
            "deducciones_autorizadas": 10000,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["resultado"]["regimen_usado"] == "general"
    assert data["resultado"]["ingreso_gravable"] == 35000.0
    assert data["resultado"]["isr_a_pagar"] > 0


def test_iva_gravada(client):
    """IVA gravada: $100,000 al 16%."""
    response = client.post(
        "/calc/iva",
        json={
            "monto_operacion": 100000,
            "tipo_operacion": "gravada",
            "iva_acreditable": 5000,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["tasa_aplicada"] == 16.0
    assert data["iva_trasladado"] == 16000.0
    assert data["iva_a_pagar"] == 11000.0


def test_iva_tasa_cero(client):
    """IVA tasa 0%."""
    response = client.post(
        "/calc/iva",
        json={
            "monto_operacion": 50000,
            "tipo_operacion": "tasa_cero",
            "iva_acreditable": 3000,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["iva_trasladado"] == 0
    assert data["iva_a_pagar"] == -3000.0  # Saldo a favor


def test_imss(client):
    """Cuotas IMSS para SBC de $500 diarios."""
    response = client.post(
        "/calc/imss",
        json={
            "salario_base_cotizacion": 500,
            "num_trabajadores": 1,
            "riesgo_trabajo": "clase_II",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["cuota_patronal_mensual"] > 0
    assert data["cuota_obrera_mensual"] > 0
    assert data["total_mensual"] > data["cuota_patronal_mensual"]
    assert "desglose_ramos" in data


def test_compare_regimes(client):
    """Comparador: ingresos de $500K anuales."""
    response = client.post(
        "/calc/compare-regimes",
        json={
            "ingreso_anual_estimado": 500000,
            "tipo_persona": "fisica",
            "gastos_deducibles_estimados": 100000,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["comparaciones"]) >= 2
    assert data["recomendacion"] != ""
    assert data["ahorro_estimado"] >= 0


def test_isr_tables(client):
    """Endpoint de tablas ISR publicas."""
    response = client.get("/calc/isr/tables")
    assert response.status_code == 200
    data = response.json()
    assert data["year"] == 2026
    assert data["factor_actualizacion"] == 1.1321
    assert len(data["isr_mensual"]) == 11
    assert len(data["resico_mensual"]) == 5
