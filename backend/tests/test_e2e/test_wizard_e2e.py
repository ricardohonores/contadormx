"""E2E: Flujo completo del wizard interactivo."""


WIZARD_ANSWERS = [
    {"value": "tecnologia"},     # giro
    {"value": "50k_100k"},       # ingreso_estimado
    {"value": "2_5"},            # num_socios
    {"value": "posible"},        # busca_inversion
    {"value": "1_5"},            # tiene_empleados
    {"value": "media"},          # importancia_deducciones
    {"value": "semanas"},        # urgencia
    {"value": "bajo"},           # presupuesto_constitucion
]


class TestWizardFlowE2E:
    def test_wizard_start(self, api):
        resp = api.post("/wizard/start", json={"tipo_persona": "fisica"})
        assert resp.status_code == 200
        data = resp.json()
        assert "session_id" in data
        assert data["current_step"]["step_number"] == 1
        assert data["progress_percent"] == 0.0
        assert data["can_go_back"] is False
        assert data["completed"] is False

    def test_wizard_full_flow(self, api):
        """Flujo completo: start -> 8 pasos -> resultado."""
        # Start
        start = api.post("/wizard/start", json={"tipo_persona": "fisica"})
        assert start.status_code == 200
        session_id = start.json()["session_id"]

        # Enviar 8 respuestas
        for step_num in range(1, 9):
            resp = api.post("/wizard/step", json={
                "session_id": session_id,
                "step_number": step_num,
                "answer": WIZARD_ANSWERS[step_num - 1],
            })
            assert resp.status_code == 200
            data = resp.json()

            if step_num < 8:
                assert data["completed"] is False
                assert data["current_step"]["step_number"] == step_num + 1
                assert data["progress_percent"] > 0
            else:
                assert data["completed"] is True
                assert data["progress_percent"] == 100

        # Obtener resultado
        result = api.get(f"/wizard/result/{session_id}")
        assert result.status_code == 200
        rec = result.json()

        # Verificar estructura del resultado
        assert len(rec["sociedades_recomendadas"]) > 0
        assert len(rec["regimenes_recomendados"]) > 0
        assert len(rec["checklist_tramites"]) >= 3
        assert rec["carga_fiscal_estimada_mensual"] > 0
        assert len(rec["notas_importantes"]) > 0

        # Verificar que recomendo algo coherente
        sociedad_tipos = [s["tipo_sociedad"] for s in rec["sociedades_recomendadas"]]
        assert any(t in ["SAS", "SRL", "SA", "SAPI", "SC"] for t in sociedad_tipos)

        # Con empleados, debe incluir alta IMSS en checklist
        tramites = [c["tramite"] for c in rec["checklist_tramites"]]
        assert any("IMSS" in t for t in tramites)

    def test_wizard_invalid_session(self, api):
        resp = api.post("/wizard/step", json={
            "session_id": "00000000-0000-0000-0000-000000000000",
            "step_number": 1,
            "answer": {"value": "comercio"},
        })
        assert resp.status_code == 404

    def test_wizard_result_not_completed(self, api):
        """Resultado de wizard no completado -> 400."""
        start = api.post("/wizard/start", json={"tipo_persona": "fisica"})
        session_id = start.json()["session_id"]
        resp = api.get(f"/wizard/result/{session_id}")
        assert resp.status_code == 400

    def test_wizard_result_invalid_id(self, api):
        resp = api.get("/wizard/result/00000000-0000-0000-0000-000000000000")
        assert resp.status_code == 404
