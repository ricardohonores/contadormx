from typing import List, Optional

from pydantic import BaseModel, Field


class WizardStartRequest(BaseModel):
    tipo_persona: str = Field(default="fisica", pattern="^(fisica|moral)$")


class WizardStepRequest(BaseModel):
    session_id: str
    step_number: int
    answer: dict


class WizardOption(BaseModel):
    value: str
    label: str


class WizardStep(BaseModel):
    step_number: int
    total_steps: int
    question: str
    description: str
    field_type: str
    options: Optional[List[WizardOption]] = None


class WizardStepResponse(BaseModel):
    session_id: str
    current_step: Optional[WizardStep] = None
    progress_percent: float
    can_go_back: bool = True
    completed: bool = False


class SocietyRecommendation(BaseModel):
    tipo_sociedad: str
    nombre_completo: str
    capital_minimo: float
    ventajas: List[str]
    desventajas: List[str]
    score_match: float


class RegimeRecommendation(BaseModel):
    regimen: str
    clave_sat: str
    isr_estimado_mensual: float
    obligaciones: List[str]
    score_match: float


class TramiteChecklist(BaseModel):
    paso: int
    tramite: str
    descripcion: str
    donde: str
    url: Optional[str] = None
    tiempo_estimado: str
    costo_estimado: Optional[str] = None
    documentos_necesarios: List[str]


class WizardResultResponse(BaseModel):
    session_id: str
    sociedades_recomendadas: List[SocietyRecommendation]
    regimenes_recomendados: List[RegimeRecommendation]
    checklist_tramites: List[TramiteChecklist]
    carga_fiscal_estimada_mensual: float
    notas_importantes: List[str]
