from fastapi import APIRouter

from schemas.calculator import (
    CompareRegimesRequest,
    CompareRegimesResponse,
    IMSSRequest,
    IMSSResponse,
    ISRPersonaFisicaRequest,
    ISRResponse,
    IVARequest,
    IVAResponse,
)
from services.imss_calculator import calcular_cuotas_imss
from services.isr_calculator import calcular_isr_persona_fisica
from services.iva_calculator import calcular_iva
from services.regime_comparator import comparar_regimenes

router = APIRouter(prefix="/calc", tags=["Calculadoras"])


@router.post("/isr/persona-fisica", response_model=ISRResponse)
async def calcular_isr_pf(request: ISRPersonaFisicaRequest):
    """Calcula el ISR para personas fisicas segun su regimen."""
    resultado = calcular_isr_persona_fisica(
        ingreso_mensual=request.ingreso_mensual,
        regimen=request.regimen.value,
        periodo=request.periodo,
        deducciones_autorizadas=request.deducciones_autorizadas,
        retencion_isr=request.retencion_isr,
    )
    return ISRResponse(**resultado)


@router.post("/iva", response_model=IVAResponse)
async def calcular_iva_endpoint(request: IVARequest):
    """Calcula el IVA de una operacion."""
    resultado = calcular_iva(
        monto_operacion=request.monto_operacion,
        tipo_operacion=request.tipo_operacion,
        iva_acreditable=request.iva_acreditable,
        zona_fronteriza=request.zona_fronteriza,
    )
    return IVAResponse(**resultado)


@router.post("/imss", response_model=IMSSResponse)
async def calcular_imss_endpoint(request: IMSSRequest):
    """Calcula las cuotas obrero-patronales IMSS 2026."""
    resultado = calcular_cuotas_imss(
        salario_base_cotizacion=request.salario_base_cotizacion,
        num_trabajadores=request.num_trabajadores,
        riesgo_trabajo=request.riesgo_trabajo,
    )
    return IMSSResponse(**resultado)


@router.post("/compare-regimes", response_model=CompareRegimesResponse)
async def comparar_regimenes_endpoint(request: CompareRegimesRequest):
    """Compara regimenes fiscales y recomienda el mas conveniente."""
    resultado = comparar_regimenes(
        ingreso_anual_estimado=request.ingreso_anual_estimado,
        tipo_persona=request.tipo_persona,
        gastos_deducibles_estimados=request.gastos_deducibles_estimados,
        num_empleados=request.num_empleados,
        giro=request.giro,
    )
    return CompareRegimesResponse(**resultado)


@router.get("/isr/tables")
async def get_isr_tables():
    """Retorna las tablas ISR 2026 como referencia publica."""
    from fiscal_data.isr_tables_2026 import (
        ISR_MENSUAL_2026,
        RESICO_MENSUAL_2026,
    )

    return {
        "year": 2026,
        "factor_actualizacion": 1.1321,
        "isr_mensual": [
            {
                "limite_inferior": li,
                "limite_superior": ls if ls != float("inf") else "En adelante",
                "cuota_fija": cf,
                "porcentaje_excedente": pct,
            }
            for li, ls, cf, pct in ISR_MENSUAL_2026
        ],
        "resico_mensual": [
            {
                "limite_inferior": li,
                "limite_superior": ls,
                "tasa": t,
            }
            for li, ls, t in RESICO_MENSUAL_2026
        ],
        "fuente": "Anexo 8 RMF 2026, DOF 28/12/2025",
    }
