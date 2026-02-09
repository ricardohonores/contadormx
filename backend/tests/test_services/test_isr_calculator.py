"""
Tests unitarios para el servicio de calculo ISR.

Valida resultados contra tablas del Anexo 8 RMF 2026.
"""

from services.isr_calculator import (
    calcular_isr_arrendamiento,
    calcular_isr_persona_fisica,
    calcular_isr_persona_moral,
    calcular_isr_regimen_general,
    calcular_isr_resico,
    calcular_isr_sueldos,
)


# ---------- RESICO ----------

class TestISRResico:
    def test_resico_rango_1_pct(self):
        """$20,000 mensuales -> 1% = $200."""
        r = calcular_isr_resico(20_000, "mensual")
        assert r["resultado"]["tasa_efectiva"] == 1.0
        assert r["resultado"]["isr_a_pagar"] == 200.0
        assert r["resultado"]["regimen_usado"] == "resico"

    def test_resico_rango_1_1_pct(self):
        """$30,000 mensuales -> 1.1% = $330."""
        r = calcular_isr_resico(30_000, "mensual")
        assert r["resultado"]["tasa_efectiva"] == 1.1
        assert r["resultado"]["isr_a_pagar"] == 330.0

    def test_resico_rango_1_5_pct(self):
        """$60,000 mensuales -> 1.5% = $900."""
        r = calcular_isr_resico(60_000, "mensual")
        assert r["resultado"]["tasa_efectiva"] == 1.5
        assert r["resultado"]["isr_a_pagar"] == 900.0

    def test_resico_rango_2_pct(self):
        """$100,000 mensuales -> 2.0% = $2,000."""
        r = calcular_isr_resico(100_000, "mensual")
        assert r["resultado"]["tasa_efectiva"] == 2.0
        assert r["resultado"]["isr_a_pagar"] == 2_000.0

    def test_resico_rango_2_5_pct(self):
        """$250,000 mensuales -> 2.5% = $6,250."""
        r = calcular_isr_resico(250_000, "mensual")
        assert r["resultado"]["tasa_efectiva"] == 2.5
        assert r["resultado"]["isr_a_pagar"] == 6_250.0

    def test_resico_anual_rango_bajo(self):
        """$200,000 anuales -> 1.0% = $2,000."""
        r = calcular_isr_resico(200_000, "anual")
        assert r["resultado"]["tasa_efectiva"] == 1.0
        assert r["resultado"]["isr_a_pagar"] == 2_000.0

    def test_resico_supera_limite_anual(self):
        """$400,000 mensuales x 12 = $4.8M > $3.5M -> inelegible."""
        r = calcular_isr_resico(400_000, "mensual")
        assert r["resultado"]["isr_a_pagar"] == 0
        assert "INELEGIBLE" in r["notas"][0]

    def test_resico_sin_deducciones(self):
        """RESICO no permite deducciones."""
        r = calcular_isr_resico(25_000, "mensual")
        assert "No se permiten deducciones" in r["notas"][1]


# ---------- Regimen General ----------

class TestISRGeneral:
    def test_general_primer_rango(self):
        """Ingreso bajo: 1.92% sobre excedente."""
        r = calcular_isr_regimen_general(5_000, "mensual")
        assert r["resultado"]["regimen_usado"] == "general"
        assert r["resultado"]["porcentaje_excedente"] == 1.92
        assert r["resultado"]["cuota_fija"] == 0.0
        assert r["resultado"]["isr_a_pagar"] > 0

    def test_general_con_deducciones(self):
        """Deducciones reducen ingreso gravable."""
        sin_ded = calcular_isr_regimen_general(50_000, "mensual")
        con_ded = calcular_isr_regimen_general(50_000, "mensual", 15_000)
        assert con_ded["resultado"]["isr_a_pagar"] < sin_ded["resultado"]["isr_a_pagar"]
        assert con_ded["resultado"]["ingreso_gravable"] == 35_000.0

    def test_general_deducciones_exceden_ingreso(self):
        """Deducciones > ingreso -> gravable = 0, ISR = 0."""
        r = calcular_isr_regimen_general(10_000, "mensual", 15_000)
        assert r["resultado"]["ingreso_gravable"] == 0.0
        assert r["resultado"]["isr_a_pagar"] == 0.0

    def test_general_ingreso_alto(self):
        """Ingreso alto: tasa marginal 35%."""
        r = calcular_isr_regimen_general(5_000_000, "mensual")
        assert r["resultado"]["porcentaje_excedente"] == 35.0

    def test_general_anual(self):
        """Calculo anual: tabla Art. 152."""
        r = calcular_isr_regimen_general(500_000, "anual")
        assert r["resultado"]["tabla_aplicada"] == "anual_2026"
        assert r["resultado"]["isr_a_pagar"] > 0


# ---------- Sueldos y Salarios ----------

class TestISRSueldos:
    def test_sueldos_con_subsidio(self):
        """Salario bajo recibe subsidio al empleo."""
        r = calcular_isr_sueldos(3_000)
        assert r["resultado"]["regimen_usado"] == "sueldos_salarios"
        assert r["resultado"]["subsidio_empleo"] > 0

    def test_sueldos_sin_subsidio(self):
        """Salario alto: subsidio = 0."""
        r = calcular_isr_sueldos(50_000)
        assert r["resultado"]["subsidio_empleo"] == 0.0


# ---------- Arrendamiento ----------

class TestISRArrendamiento:
    def test_arrendamiento_deduccion_ciega(self):
        """Deduccion ciega = 35% del ingreso."""
        r = calcular_isr_arrendamiento(20_000)
        assert r["resultado"]["regimen_usado"] == "arrendamiento"
        assert r["resultado"]["ingreso_gravable"] == 13_000.0  # 20,000 - 35%

    def test_arrendamiento_deducciones_reales(self):
        """Deducciones reales con comprobantes."""
        r = calcular_isr_arrendamiento(20_000, 5_000, usar_deduccion_ciega=False)
        assert r["resultado"]["ingreso_gravable"] == 15_000.0


# ---------- Persona Moral ----------

class TestISRPersonaMoral:
    def test_pm_tasa_30_pct(self):
        """PM: 30% sobre utilidad fiscal."""
        r = calcular_isr_persona_moral(1_000_000, 400_000)
        assert r["resultado"]["tasa_isr"] == 30.0
        assert r["resultado"]["utilidad_fiscal"] == 600_000.0
        assert r["resultado"]["isr_a_pagar"] == 180_000.0

    def test_pm_con_perdidas(self):
        """PM: perdidas reducen base gravable."""
        r = calcular_isr_persona_moral(1_000_000, 400_000, 200_000)
        assert r["resultado"]["utilidad_fiscal"] == 400_000.0
        assert r["resultado"]["isr_a_pagar"] == 120_000.0

    def test_pm_sin_utilidad(self):
        """PM: deducciones > ingresos -> utilidad 0."""
        r = calcular_isr_persona_moral(500_000, 600_000)
        assert r["resultado"]["utilidad_fiscal"] == 0.0
        assert r["resultado"]["isr_a_pagar"] == 0.0


# ---------- Delegacion por regimen ----------

class TestISRPersonaFisica:
    def test_delega_resico(self):
        r = calcular_isr_persona_fisica(25_000, "626")
        assert r["resultado"]["regimen_usado"] == "resico"

    def test_delega_general(self):
        r = calcular_isr_persona_fisica(45_000, "612", deducciones_autorizadas=10_000)
        assert r["resultado"]["regimen_usado"] == "general"

    def test_delega_sueldos(self):
        r = calcular_isr_persona_fisica(15_000, "605")
        assert r["resultado"]["regimen_usado"] == "sueldos_salarios"

    def test_delega_arrendamiento(self):
        r = calcular_isr_persona_fisica(20_000, "606")
        assert r["resultado"]["regimen_usado"] == "arrendamiento"
