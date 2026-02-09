from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class FiscalEventResponse(BaseModel):
    id: str
    titulo: str
    descripcion: Optional[str] = None
    fecha_limite: date
    tipo: str
    regimenes_aplica: list
    tipo_persona: Optional[str] = None
    obligatorio: bool = True
    multa_incumplimiento: Optional[str] = None
    url_sat: Optional[str] = None


class CalendarMonthResponse(BaseModel):
    year: int
    month: int
    eventos: List[FiscalEventResponse]
    total_eventos: int


class UpcomingEventsResponse(BaseModel):
    eventos: List[FiscalEventResponse]
    dias_consultados: int


class ReminderRequest(BaseModel):
    event_id: Optional[str] = None
    titulo: str = Field(..., max_length=200)
    descripcion: Optional[str] = None
    fecha: date
    dias_anticipacion: int = Field(default=3, ge=1, le=30)
    repetir: str = Field(default="none", pattern="^(none|mensual|bimestral|anual)$")


class ReminderResponse(BaseModel):
    id: str
    titulo: str
    fecha: date
    dias_anticipacion: int
    repetir: str
    created_at: datetime
