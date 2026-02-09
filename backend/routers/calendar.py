from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user, get_optional_user
from database.config import get_db
from models.calendar_event import UserReminder
from models.user import User
from schemas.calendar import (
    CalendarMonthResponse,
    ReminderRequest,
    ReminderResponse,
    UpcomingEventsResponse,
)
from services.fiscal_calendar import get_fiscal_events, get_upcoming_events

router = APIRouter(prefix="/calendar", tags=["Calendario"])


@router.get("/events")
async def list_events(
    year: int = Query(default=2026),
    month: int | None = Query(default=None, ge=1, le=12),
    regimen: str | None = Query(default=None),
    tipo_persona: str | None = Query(default=None),
):
    """Lista eventos fiscales filtrados por ano, mes, regimen y tipo."""
    eventos = get_fiscal_events(
        year=year, month=month, regimen=regimen, tipo_persona=tipo_persona
    )
    return {
        "year": year,
        "month": month,
        "regimen_filtro": regimen,
        "eventos": eventos,
        "total_eventos": len(eventos),
    }


@router.get("/events/{year}/{month}", response_model=CalendarMonthResponse)
async def get_month_events(
    year: int,
    month: int,
    regimen: str | None = Query(default=None),
    tipo_persona: str | None = Query(default=None),
):
    """Obtiene eventos de un mes especifico."""
    if not (1 <= month <= 12):
        raise HTTPException(status_code=400, detail="Mes invalido (1-12)")

    eventos = get_fiscal_events(
        year=year, month=month, regimen=regimen, tipo_persona=tipo_persona
    )
    return CalendarMonthResponse(
        year=year,
        month=month,
        eventos=eventos,
        total_eventos=len(eventos),
    )


@router.get("/upcoming", response_model=UpcomingEventsResponse)
async def get_upcoming(
    days: int = Query(default=30, ge=1, le=90),
    user: User | None = Depends(get_optional_user),
):
    """Obtiene los eventos de los proximos N dias."""
    regimen = user.regimen_fiscal if user else None
    tipo_persona = user.tipo_persona if user else None

    eventos = get_upcoming_events(
        days=days, regimen=regimen, tipo_persona=tipo_persona
    )
    return UpcomingEventsResponse(
        eventos=eventos,
        dias_consultados=days,
    )


@router.post("/reminders", response_model=ReminderResponse)
async def create_reminder(
    request: ReminderRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Crea un recordatorio personalizado."""
    reminder = UserReminder(
        user_id=user.id,
        event_id=request.event_id,
        titulo=request.titulo,
        descripcion=request.descripcion,
        fecha=request.fecha,
        dias_anticipacion=request.dias_anticipacion,
        repetir=request.repetir,
    )
    db.add(reminder)
    db.commit()
    db.refresh(reminder)

    return ReminderResponse(
        id=str(reminder.id),
        titulo=reminder.titulo,
        fecha=reminder.fecha,
        dias_anticipacion=reminder.dias_anticipacion,
        repetir=reminder.repetir,
        created_at=reminder.created_at,
    )


@router.get("/reminders")
async def list_reminders(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Lista los recordatorios del usuario."""
    reminders = (
        db.query(UserReminder)
        .filter(UserReminder.user_id == user.id)
        .order_by(UserReminder.fecha.asc())
        .all()
    )
    return [
        {
            "id": str(r.id),
            "titulo": r.titulo,
            "descripcion": r.descripcion,
            "fecha": r.fecha.isoformat(),
            "dias_anticipacion": r.dias_anticipacion,
            "repetir": r.repetir,
            "notificado": r.notificado,
        }
        for r in reminders
    ]
