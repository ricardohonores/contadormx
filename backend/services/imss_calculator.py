"""
Servicio de calculo de cuotas IMSS obrero-patronales 2026.

Incluye incremento gradual de cuota patronal CyV (4o ajuste desde reforma 2020).
Fuente: Ley del Seguro Social y DOF 16/12/2020.
"""

from fiscal_data.imss_quotas_2026 import (
    CYV_OBRERO,
    CYV_PATRON_ESCALONADO_2026,
    DIAS_MES_IMSS,
    EYM_CUOTA_FIJA_PATRON,
    EYM_EXCEDENTE_OBRERO,
    EYM_EXCEDENTE_PATRON,
    EYM_PRESTACIONES_DINERO_OBRERO,
    EYM_PRESTACIONES_DINERO_PATRON,
    EYM_PRESTACIONES_ESPECIE_OBRERO,
    EYM_PRESTACIONES_ESPECIE_PATRON,
    FACTOR_INTEGRACION_MINIMO,
    GUARDERIAS_PATRON,
    INFONAVIT_PATRON,
    IYV_OBRERO,
    IYV_PATRON,
    RETIRO_PATRON,
    RIESGO_TRABAJO,
    SALARIO_MINIMO_DIARIO_2026,
    TOPE_SBC_DIARIO,
    UMA_DIARIA_2026,
)


def _cuota_cyv_patron(sbc_diario: float) -> float:
    """Calcula la cuota patronal CyV 2026 segun escala salarial."""
    veces_uma = sbc_diario / UMA_DIARIA_2026
    for li, ls, tasa in CYV_PATRON_ESCALONADO_2026:
        if li <= veces_uma <= ls:
            return tasa
    return CYV_PATRON_ESCALONADO_2026[-1][2]


def calcular_cuotas_imss(
    salario_base_cotizacion: float,
    num_trabajadores: int = 1,
    riesgo_trabajo: str = "clase_II",
) -> dict:
    """
    Calcula las cuotas obrero-patronales IMSS 2026 mensuales.

    Args:
        salario_base_cotizacion: SBC diario del trabajador.
        num_trabajadores: Cantidad de trabajadores.
        riesgo_trabajo: Clase de riesgo ("clase_I" a "clase_V").

    Returns:
        Dict con desglose completo por ramo de seguro.
    """
    sbc = min(salario_base_cotizacion, TOPE_SBC_DIARIO)
    sm = SALARIO_MINIMO_DIARIO_2026
    uma = UMA_DIARIA_2026
    dias = DIAS_MES_IMSS

    # Base mensual
    sbc_mensual = sbc * dias

    # 1. Riesgo de Trabajo (solo patron)
    rt_tasa = RIESGO_TRABAJO.get(riesgo_trabajo, RIESGO_TRABAJO["clase_II"])
    rt_patron = sbc_mensual * (rt_tasa / 100)

    # 2. Enfermedades y Maternidad
    # 2a. Cuota fija: patron paga 20.40% de 1 SM
    eym_fija_patron = sm * dias * (EYM_CUOTA_FIJA_PATRON / 100)

    # 2b. Excedente de 3 UMA
    excedente_3uma = max(sbc - (uma * 3), 0) * dias
    eym_exc_patron = excedente_3uma * (EYM_EXCEDENTE_PATRON / 100)
    eym_exc_obrero = excedente_3uma * (EYM_EXCEDENTE_OBRERO / 100)

    # 2c. Prestaciones en especie
    eym_especie_patron = sbc_mensual * (EYM_PRESTACIONES_ESPECIE_PATRON / 100)
    eym_especie_obrero = sbc_mensual * (EYM_PRESTACIONES_ESPECIE_OBRERO / 100)

    # 2d. Prestaciones en dinero
    eym_dinero_patron = sbc_mensual * (EYM_PRESTACIONES_DINERO_PATRON / 100)
    eym_dinero_obrero = sbc_mensual * (EYM_PRESTACIONES_DINERO_OBRERO / 100)

    eym_patron_total = (
        eym_fija_patron + eym_exc_patron + eym_especie_patron + eym_dinero_patron
    )
    eym_obrero_total = eym_exc_obrero + eym_especie_obrero + eym_dinero_obrero

    # 3. Invalidez y Vida
    iyv_patron = sbc_mensual * (IYV_PATRON / 100)
    iyv_obrero = sbc_mensual * (IYV_OBRERO / 100)

    # 4. Guarderias y Prestaciones Sociales (solo patron)
    guard_patron = sbc_mensual * (GUARDERIAS_PATRON / 100)

    # 5. Retiro (solo patron)
    retiro_patron = sbc_mensual * (RETIRO_PATRON / 100)

    # 6. Cesantia en Edad Avanzada y Vejez (escalonado 2026)
    cyv_patron_tasa = _cuota_cyv_patron(sbc)
    cyv_patron = sbc_mensual * (cyv_patron_tasa / 100)
    cyv_obrero = sbc_mensual * (CYV_OBRERO / 100)

    # 7. INFONAVIT (solo patron)
    infonavit_patron = sbc_mensual * (INFONAVIT_PATRON / 100)

    # Totales por trabajador
    cuota_patronal = (
        rt_patron + eym_patron_total + iyv_patron
        + guard_patron + retiro_patron + cyv_patron + infonavit_patron
    )
    cuota_obrera = eym_obrero_total + iyv_obrero + cyv_obrero

    # Multiplicar por numero de trabajadores
    total_patronal = cuota_patronal * num_trabajadores
    total_obrera = cuota_obrera * num_trabajadores
    total = total_patronal + total_obrera

    return {
        "cuota_patronal_mensual": round(total_patronal, 2),
        "cuota_obrera_mensual": round(total_obrera, 2),
        "total_mensual": round(total, 2),
        "por_trabajador": {
            "cuota_patronal": round(cuota_patronal, 2),
            "cuota_obrera": round(cuota_obrera, 2),
        },
        "desglose_ramos": {
            "Riesgo de Trabajo": round(rt_patron * num_trabajadores, 2),
            "Enfermedades y Maternidad (patron)": round(eym_patron_total * num_trabajadores, 2),
            "Enfermedades y Maternidad (obrero)": round(eym_obrero_total * num_trabajadores, 2),
            "Invalidez y Vida (patron)": round(iyv_patron * num_trabajadores, 2),
            "Invalidez y Vida (obrero)": round(iyv_obrero * num_trabajadores, 2),
            "Guarderias": round(guard_patron * num_trabajadores, 2),
            "Retiro (SAR)": round(retiro_patron * num_trabajadores, 2),
            "Cesantia y Vejez (patron)": round(cyv_patron * num_trabajadores, 2),
            "Cesantia y Vejez (obrero)": round(cyv_obrero * num_trabajadores, 2),
            "INFONAVIT": round(infonavit_patron * num_trabajadores, 2),
        },
        "factor_integracion": FACTOR_INTEGRACION_MINIMO,
        "sbc_diario_usado": round(sbc, 2),
        "tope_sbc_aplicado": sbc < salario_base_cotizacion,
        "clase_riesgo": riesgo_trabajo,
        "tasa_rt": rt_tasa,
        "tasa_cyv_patron": cyv_patron_tasa,
        "num_trabajadores": num_trabajadores,
        "notas": [
            f"SBC diario utilizado: ${sbc:,.2f} "
            + (f"(topado a {TOPE_SBC_DIARIO:,.2f})" if sbc < salario_base_cotizacion else ""),
            f"Cuota CyV patron 2026: {cyv_patron_tasa}% (4o ajuste escalonado, reforma 2020)",
            "El incremento gradual de CyV continuara anualmente hasta 2030",
            "Cuota obrera CyV permanece fija en 1.125%",
        ],
    }
