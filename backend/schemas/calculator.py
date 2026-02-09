from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class RegimenFiscalPF(str, Enum):
    RESICO = "626"
    ACTIVIDADES_EMPRESARIALES = "612"
    SUELDOS_SALARIOS = "605"
    ARRENDAMIENTO = "606"
    PLATAFORMAS_DIGITALES = "625"


class ISRPersonaFisicaRequest(BaseModel):
    ingreso_mensual: float = Field(..., gt=0)
    regimen: RegimenFiscalPF
    periodo: str = Field(default="mensual", pattern="^(mensual|anual)$")
    deducciones_autorizadas: float = Field(default=0, ge=0)
    retencion_isr: float = Field(default=0, ge=0)

    model_config = {
        "json_schema_extra": {
            "example": {
                "ingreso_mensual": 45000.0,
                "regimen": "626",
                "periodo": "mensual",
            }
        }
    }


class ISRResult(BaseModel):
    ingreso_gravable: float
    limite_inferior: float
    excedente: float
    porcentaje_excedente: float
    impuesto_marginal: float
    cuota_fija: float
    isr_causado: float
    subsidio_empleo: float = 0
    isr_a_pagar: float
    tasa_efectiva: float
    regimen_usado: str
    tabla_aplicada: str


class ISRResponse(BaseModel):
    resultado: ISRResult
    desglose: dict
    notas: List[str]
    disclaimer: str = "Este calculo es informativo. Consulte a un contador certificado."


class IVARequest(BaseModel):
    monto_operacion: float = Field(..., gt=0)
    tipo_operacion: str = Field(
        default="gravada", pattern="^(gravada|exenta|tasa_cero)$"
    )
    iva_acreditable: float = Field(default=0, ge=0)
    zona_fronteriza: bool = Field(default=False)


class IVAResponse(BaseModel):
    monto_operacion: float
    tasa_aplicada: float
    iva_trasladado: float
    iva_acreditable: float
    iva_a_pagar: float
    monto_total_con_iva: float
    tipo_operacion: str
    desglose: dict
    notas: List[str]


class IMSSRequest(BaseModel):
    salario_base_cotizacion: float = Field(..., gt=0)
    num_trabajadores: int = Field(default=1, ge=1)
    riesgo_trabajo: str = Field(
        default="clase_II",
        pattern="^(clase_I|clase_II|clase_III|clase_IV|clase_V)$",
    )


class IMSSResponse(BaseModel):
    cuota_patronal_mensual: float
    cuota_obrera_mensual: float
    total_mensual: float
    desglose_ramos: dict
    factor_integracion: float
    notas: List[str]


class CompareRegimesRequest(BaseModel):
    ingreso_anual_estimado: float = Field(..., gt=0)
    tipo_persona: str = Field(default="fisica", pattern="^(fisica|moral)$")
    gastos_deducibles_estimados: float = Field(default=0, ge=0)
    num_empleados: int = Field(default=0, ge=0)
    giro: Optional[str] = None


class RegimeComparison(BaseModel):
    regimen: str
    clave_sat: str
    isr_estimado_anual: float
    iva_estimado_anual: float
    imss_estimado_anual: float
    carga_fiscal_total: float
    tasa_efectiva: float
    puede_deducir: bool
    requisitos: List[str]
    ventajas: List[str]
    desventajas: List[str]
    elegible: bool
    razon_no_elegible: Optional[str] = None


class CompareRegimesResponse(BaseModel):
    comparaciones: List[RegimeComparison]
    recomendacion: str
    razon_recomendacion: str
    ahorro_estimado: float
    disclaimer: str
