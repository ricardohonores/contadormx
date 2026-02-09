"""
Tests de validacion de datos fiscales 2026.

Verifica la integridad de las tablas ISR, RESICO, UMA e IMSS.
"""

from fiscal_data.isr_tables_2026 import (
    ISR_ANUAL_2026,
    ISR_MENSUAL_2026,
    ISR_PERSONA_MORAL_TASA,
    RESICO_ANUAL_2026,
    RESICO_MENSUAL_2026,
    RESICO_PF_LIMITE_ANUAL,
    SUBSIDIO_EMPLEO_MENSUAL_2026,
)
from fiscal_data.uma_values import (
    UMA_DIARIA_2026 as UMA_DIARIA,
    UMA_MENSUAL_2026 as UMA_MENSUAL,
    UMA_ANUAL_2026 as UMA_ANUAL,
)


class TestTablaISRMensual:
    def test_tiene_11_rangos(self):
        """La tabla mensual ISR 2026 tiene 11 rangos."""
        assert len(ISR_MENSUAL_2026) == 11

    def test_primer_rango_inicia_en_001(self):
        assert ISR_MENSUAL_2026[0][0] == 0.01

    def test_ultimo_rango_es_infinito(self):
        assert ISR_MENSUAL_2026[-1][1] == float("inf")

    def test_rangos_contiguos(self):
        """Los rangos no deben tener huecos significativos."""
        for i in range(len(ISR_MENSUAL_2026) - 1):
            ls_actual = ISR_MENSUAL_2026[i][1]
            li_siguiente = ISR_MENSUAL_2026[i + 1][0]
            assert li_siguiente - ls_actual < 1.0  # Diferencia menor a $1

    def test_cuotas_fijas_crecientes(self):
        """Las cuotas fijas deben ser crecientes."""
        for i in range(len(ISR_MENSUAL_2026) - 1):
            cf_actual = ISR_MENSUAL_2026[i][2]
            cf_siguiente = ISR_MENSUAL_2026[i + 1][2]
            assert cf_siguiente >= cf_actual

    def test_tasas_crecientes(self):
        """Los porcentajes excedente deben ser crecientes."""
        for i in range(len(ISR_MENSUAL_2026) - 1):
            tasa_actual = ISR_MENSUAL_2026[i][3]
            tasa_siguiente = ISR_MENSUAL_2026[i + 1][3]
            assert tasa_siguiente >= tasa_actual

    def test_tasa_maxima_35_pct(self):
        """La tasa marginal maxima es 35%."""
        assert ISR_MENSUAL_2026[-1][3] == 35.0


class TestTablaISRAnual:
    def test_tiene_11_rangos(self):
        assert len(ISR_ANUAL_2026) == 11

    def test_primer_rango_inicia_en_001(self):
        assert ISR_ANUAL_2026[0][0] == 0.01

    def test_mensual_x12_aprox_anual(self):
        """Limite inferior mensual x 12 ≈ limite inferior anual."""
        li_mensual = ISR_MENSUAL_2026[0][1]  # ~8,952.49
        li_anual = ISR_ANUAL_2026[0][1]      # ~107,429.88
        ratio = li_anual / li_mensual
        assert 11.5 < ratio < 12.5


class TestTablaResico:
    def test_resico_mensual_5_rangos(self):
        assert len(RESICO_MENSUAL_2026) == 5

    def test_resico_anual_5_rangos(self):
        assert len(RESICO_ANUAL_2026) == 5

    def test_tasas_resico_1_a_2_5(self):
        """Tasas RESICO van de 1% a 2.5%."""
        tasas = [t[2] for t in RESICO_MENSUAL_2026]
        assert min(tasas) == 1.0
        assert max(tasas) == 2.5

    def test_limite_resico_pf(self):
        """Limite anual RESICO PF: $3,500,000."""
        assert RESICO_PF_LIMITE_ANUAL == 3_500_000.0

    def test_resico_mensual_x12_aprox_anual(self):
        """Limite superior mensual x 12 ≈ limite superior anual."""
        ls_mensual = RESICO_MENSUAL_2026[-1][1]  # 291,666.67
        ls_anual = RESICO_ANUAL_2026[-1][1]       # 3,500,000
        assert abs(ls_mensual * 12 - ls_anual) < 10


class TestISRPersonaMoral:
    def test_tasa_30_pct(self):
        assert ISR_PERSONA_MORAL_TASA == 30.0


class TestSubsidioEmpleo:
    def test_tiene_rangos(self):
        assert len(SUBSIDIO_EMPLEO_MENSUAL_2026) > 0

    def test_subsidio_decreciente(self):
        """El subsidio disminuye conforme sube el ingreso."""
        for i in range(len(SUBSIDIO_EMPLEO_MENSUAL_2026) - 1):
            sub_actual = SUBSIDIO_EMPLEO_MENSUAL_2026[i][2]
            sub_siguiente = SUBSIDIO_EMPLEO_MENSUAL_2026[i + 1][2]
            assert sub_siguiente <= sub_actual

    def test_subsidio_alto_ingreso_es_cero(self):
        """Ingresos altos no reciben subsidio."""
        assert SUBSIDIO_EMPLEO_MENSUAL_2026[-1][2] == 0.0


class TestUMA:
    def test_uma_diaria_positiva(self):
        assert UMA_DIARIA > 0

    def test_uma_mensual_30_dias(self):
        """UMA mensual = diaria x 30.4."""
        expected = round(UMA_DIARIA * 30.4, 2)
        assert abs(UMA_MENSUAL - expected) < 1.0

    def test_uma_anual_365_dias(self):
        """UMA anual = diaria x 365."""
        expected = round(UMA_DIARIA * 365, 2)
        assert abs(UMA_ANUAL - expected) < 1.0
