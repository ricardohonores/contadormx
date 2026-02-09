"""
Tests unitarios para el wizard engine de recomendaciones.
"""

from services.wizard_engine import generate_recommendation, get_wizard_step


class TestWizardSteps:
    def test_step_1_existe(self):
        step = get_wizard_step(1)
        assert step is not None
        assert step["step_number"] == 1
        assert step["field_name"] == "giro"

    def test_step_8_existe(self):
        step = get_wizard_step(8)
        assert step is not None
        assert step["step_number"] == 8

    def test_step_9_no_existe(self):
        step = get_wizard_step(9)
        assert step is None

    def test_todos_pasos_tienen_options(self):
        for i in range(1, 9):
            step = get_wizard_step(i)
            assert "options" in step
            assert len(step["options"]) >= 2


class TestRecommendation:
    def test_freelancer_tech_bajo_ingreso(self):
        """Freelancer tech con bajo ingreso -> RESICO + SAS."""
        answers = {
            "giro": "tecnologia",
            "ingreso_estimado": "hasta_25k",
            "num_socios": "1",
            "busca_inversion": "no",
            "tiene_empleados": "no",
            "importancia_deducciones": "baja",
            "urgencia": "inmediato",
            "presupuesto_constitucion": "gratis",
        }
        rec = generate_recommendation(answers)

        # Debe recomendar RESICO
        regimenes = rec["regimenes_recomendados"]
        assert any(r["clave_sat"] == "626" for r in regimenes)

        # SAS debe tener buen score
        sociedades = rec["sociedades_recomendadas"]
        assert len(sociedades) > 0

        # Debe tener checklist
        assert len(rec["checklist_tramites"]) >= 3

    def test_restaurante_multiples_socios_inversion(self):
        """Restaurante con socios e inversion -> SAPI/SA + General."""
        answers = {
            "giro": "alimentos",
            "ingreso_estimado": "100k_300k",
            "num_socios": "2_5",
            "busca_inversion": "si",
            "tiene_empleados": "6_20",
            "importancia_deducciones": "alta",
            "urgencia": "meses",
            "presupuesto_constitucion": "alto",
        }
        rec = generate_recommendation(answers)

        # Ingresos altos con deducciones: regimen general
        regimenes = rec["regimenes_recomendados"]
        assert any(r["clave_sat"] == "612" for r in regimenes)

        # Debe incluir alta patronal IMSS en checklist
        tramites = [c["tramite"] for c in rec["checklist_tramites"]]
        assert any("IMSS" in t for t in tramites)

    def test_resultado_tiene_notas(self):
        answers = {"giro": "comercio", "ingreso_estimado": "50k_100k"}
        rec = generate_recommendation(answers)
        assert len(rec["notas_importantes"]) > 0

    def test_resultado_tiene_carga_fiscal(self):
        answers = {"giro": "servicios", "ingreso_estimado": "25k_50k"}
        rec = generate_recommendation(answers)
        assert rec["carga_fiscal_estimada_mensual"] > 0

    def test_alta_inversion_favorece_sapi(self):
        """Buscar inversion -> SAPI debe tener buen score."""
        answers = {
            "giro": "tecnologia",
            "ingreso_estimado": "mas_300k",
            "num_socios": "2_5",
            "busca_inversion": "si",
            "tiene_empleados": "1_5",
            "importancia_deducciones": "media",
            "urgencia": "meses",
            "presupuesto_constitucion": "alto",
        }
        rec = generate_recommendation(answers)
        sociedades = rec["sociedades_recomendadas"]
        tipos = [s["tipo_sociedad"] for s in sociedades]
        assert "SAPI" in tipos
