from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from auth.dependencies import get_optional_user
from database.config import get_db
from models.user import User
from models.wizard_session import WizardSession
from schemas.wizard import (
    WizardResultResponse,
    WizardStartRequest,
    WizardStepRequest,
    WizardStepResponse,
)
from services.wizard_engine import generate_recommendation, get_wizard_step

router = APIRouter(prefix="/wizard", tags=["Wizard"])

TOTAL_STEPS = 8


@router.post("/start", response_model=WizardStepResponse)
async def start_wizard(
    request: WizardStartRequest,
    user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """Inicia una nueva sesion del wizard."""
    session = WizardSession(
        user_id=user.id if user else None,
        tipo_persona=request.tipo_persona,
        current_step=1,
        total_steps=TOTAL_STEPS,
        answers={},
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    step = get_wizard_step(1, request.tipo_persona)

    return WizardStepResponse(
        session_id=str(session.id),
        current_step=step,
        progress_percent=0,
        can_go_back=False,
    )


@router.post("/step", response_model=WizardStepResponse)
async def submit_step(
    request: WizardStepRequest,
    db: Session = Depends(get_db),
):
    """Envia la respuesta de un paso y avanza al siguiente."""
    session = db.query(WizardSession).filter(
        WizardSession.id == request.session_id
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Sesion no encontrada")

    if session.status == "completed":
        raise HTTPException(status_code=400, detail="Wizard ya completado")

    # Guardar respuesta
    answers = dict(session.answers) if session.answers else {}
    step_def = get_wizard_step(request.step_number, session.tipo_persona)
    if step_def:
        field_name = step_def.get("field_name", f"step_{request.step_number}")
        answers[field_name] = request.answer.get("value", "")

    session.answers = answers
    session.current_step = request.step_number + 1

    # Si terminamos todos los pasos
    if session.current_step > TOTAL_STEPS:
        session.status = "completed"
        session.completed_at = datetime.utcnow()
        recommendation = generate_recommendation(answers, session.tipo_persona)
        session.recommendation = recommendation
        db.commit()

        return WizardStepResponse(
            session_id=str(session.id),
            current_step=None,
            progress_percent=100,
            can_go_back=False,
            completed=True,
        )

    db.commit()

    next_step = get_wizard_step(session.current_step, session.tipo_persona)
    progress = ((session.current_step - 1) / TOTAL_STEPS) * 100

    return WizardStepResponse(
        session_id=str(session.id),
        current_step=next_step,
        progress_percent=round(progress, 1),
        can_go_back=session.current_step > 1,
    )


@router.get("/result/{session_id}", response_model=WizardResultResponse)
async def get_result(session_id: str, db: Session = Depends(get_db)):
    """Obtiene el resultado/recomendacion de un wizard completado."""
    session = db.query(WizardSession).filter(
        WizardSession.id == session_id
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Sesion no encontrada")

    if session.status != "completed" or not session.recommendation:
        raise HTTPException(status_code=400, detail="Wizard no completado aun")

    rec = session.recommendation
    return WizardResultResponse(
        session_id=str(session.id),
        sociedades_recomendadas=rec["sociedades_recomendadas"],
        regimenes_recomendados=rec["regimenes_recomendados"],
        checklist_tramites=rec["checklist_tramites"],
        carga_fiscal_estimada_mensual=rec["carga_fiscal_estimada_mensual"],
        notas_importantes=rec["notas_importantes"],
    )
