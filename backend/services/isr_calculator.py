"""
Servicio de calculo de ISR para personas fisicas y morales.

Aplica tablas del Anexo 8 RMF 2026 publicado en DOF 28/12/2025.
"""

from typing import Optional

from fiscal_data.isr_tables_2026 import (
    ISR_ANUAL_2026,
    ISR_MENSUAL_2026,
    ISR_PERSONA_MORAL_TASA,
    RESICO_ANUAL_2026,
    RESICO_MENSUAL_2026,
    RESICO_PF_LIMITE_ANUAL,
    SUBSIDIO_EMPLEO_MENSUAL_2026,
)


def calcular_isr_regimen_general(
    ingreso: float,
    periodo: str = "mensual",
    deducciones: float = 0.0,
    retencion_isr: float = 0.0,
) -> dict:
    """
    Calcula ISR para personas fisicas en regimen general (Art. 96/152 LISR).

    Args:
        ingreso: Ingreso bruto del periodo.
        periodo: "mensual" o "anual".
        deducciones: Deducciones autorizadas.
        retencion_isr: ISR ya retenido por terceros.

    Returns:
        Dict con desglose completo del calculo.
    """
    tabla = ISR_MENSUAL_2026 if periodo == "mensual" else ISR_ANUAL_2026
    ingreso_gravable = max(ingreso - deducciones, 0)

    # Buscar rango en tabla
    limite_inferior = 0.0
    cuota_fija = 0.0
    porcentaje = 0.0

    for li, ls, cf, pct in tabla:
        if li <= ingreso_gravable <= ls:
            limite_inferior = li
            cuota_fija = cf
            porcentaje = pct
            break

    excedente = max(ingreso_gravable - limite_inferior, 0)
    impuesto_marginal = excedente * (porcentaje / 100)
    isr_causado = cuota_fija + impuesto_marginal

    # Subsidio al empleo (solo aplica a sueldos y salarios, mensual)
    subsidio = 0.0
    isr_a_pagar = max(isr_causado - retencion_isr - subsidio, 0)
    tasa_efectiva = (isr_a_pagar / ingreso * 100) if ingreso > 0 else 0.0

    return {
        "resultado": {
            "ingreso_gravable": round(ingreso_gravable, 2),
            "limite_inferior": round(limite_inferior, 2),
            "excedente": round(excedente, 2),
            "porcentaje_excedente": porcentaje,
            "impuesto_marginal": round(impuesto_marginal, 2),
            "cuota_fija": round(cuota_fija, 2),
            "isr_causado": round(isr_causado, 2),
            "subsidio_empleo": round(subsidio, 2),
            "isr_a_pagar": round(isr_a_pagar, 2),
            "tasa_efectiva": round(tasa_efectiva, 2),
            "regimen_usado": "general",
            "tabla_aplicada": f"{periodo}_2026",
        },
        "desglose": {
            "paso_1": f"Ingreso gravable = {ingreso} - {deducciones} = {ingreso_gravable}",
            "paso_2": f"Excedente = {ingreso_gravable} - {limite_inferior} = {excedente}",
            "paso_3": f"Impuesto marginal = {excedente} x {porcentaje}% = {impuesto_marginal}",
            "paso_4": f"ISR causado = {cuota_fija} + {impuesto_marginal} = {isr_causado}",
            "paso_5": f"ISR a pagar = {isr_causado} - {retencion_isr} = {isr_a_pagar}",
        },
        "notas": [
            f"Tabla ISR {periodo} 2026 (factor actualizacion 1.1321)",
            "Incluye ajuste por inflacion acumulada del 13.21%",
        ],
    }


def calcular_isr_resico(
    ingreso: float,
    periodo: str = "mensual",
) -> dict:
    """
    Calcula ISR para personas fisicas en RESICO (Art. 113-E LISR).

    En RESICO no hay deducciones, el ISR se calcula sobre el ingreso
    cobrado con tasas fijas del 1% al 2.5%.
    """
    tabla = RESICO_MENSUAL_2026 if periodo == "mensual" else RESICO_ANUAL_2026
    limite_anual = RESICO_PF_LIMITE_ANUAL

    # Verificar elegibilidad
    ingreso_anual_estimado = ingreso * 12 if periodo == "mensual" else ingreso
    if ingreso_anual_estimado > limite_anual:
        return {
            "resultado": {
                "ingreso_gravable": ingreso,
                "limite_inferior": 0,
                "excedente": 0,
                "porcentaje_excedente": 0,
                "impuesto_marginal": 0,
                "cuota_fija": 0,
                "isr_causado": 0,
                "subsidio_empleo": 0,
                "isr_a_pagar": 0,
                "tasa_efectiva": 0,
                "regimen_usado": "resico",
                "tabla_aplicada": f"resico_{periodo}_2026",
            },
            "desglose": {},
            "notas": [
                f"INELEGIBLE: Ingresos estimados ({ingreso_anual_estimado:,.2f}) "
                f"superan el limite RESICO de ${limite_anual:,.2f} anuales.",
                "Debe tributar en regimen general (Actividades Empresariales).",
            ],
        }

    # Buscar tasa RESICO
    tasa = 1.0
    for li, ls, t in tabla:
        if li <= ingreso <= ls:
            tasa = t
            break

    isr_a_pagar = ingreso * (tasa / 100)
    tasa_efectiva = tasa

    return {
        "resultado": {
            "ingreso_gravable": round(ingreso, 2),
            "limite_inferior": 0.0,
            "excedente": 0.0,
            "porcentaje_excedente": tasa,
            "impuesto_marginal": round(isr_a_pagar, 2),
            "cuota_fija": 0.0,
            "isr_causado": round(isr_a_pagar, 2),
            "subsidio_empleo": 0.0,
            "isr_a_pagar": round(isr_a_pagar, 2),
            "tasa_efectiva": round(tasa_efectiva, 2),
            "regimen_usado": "resico",
            "tabla_aplicada": f"resico_{periodo}_2026",
        },
        "desglose": {
            "paso_1": f"Ingreso cobrado (sin deducciones) = {ingreso}",
            "paso_2": f"Tasa RESICO aplicable = {tasa}%",
            "paso_3": f"ISR = {ingreso} x {tasa}% = {isr_a_pagar:.2f}",
        },
        "notas": [
            "RESICO: pago definitivo mensual sobre ingresos cobrados",
            "No se permiten deducciones en este regimen",
            f"Limite anual: ${limite_anual:,.2f}",
        ],
    }


def calcular_isr_sueldos(
    ingreso_mensual: float,
) -> dict:
    """Calcula ISR para sueldos y salarios con subsidio al empleo."""
    resultado = calcular_isr_regimen_general(
        ingreso=ingreso_mensual, periodo="mensual"
    )

    # Calcular subsidio al empleo
    subsidio = 0.0
    for li, ls, sub in SUBSIDIO_EMPLEO_MENSUAL_2026:
        if li <= ingreso_mensual <= ls:
            subsidio = sub
            break

    isr_causado = resultado["resultado"]["isr_causado"]
    isr_a_pagar = max(isr_causado - subsidio, 0)
    tasa_efectiva = (isr_a_pagar / ingreso_mensual * 100) if ingreso_mensual > 0 else 0

    resultado["resultado"]["subsidio_empleo"] = round(subsidio, 2)
    resultado["resultado"]["isr_a_pagar"] = round(isr_a_pagar, 2)
    resultado["resultado"]["tasa_efectiva"] = round(tasa_efectiva, 2)
    resultado["resultado"]["regimen_usado"] = "sueldos_salarios"
    resultado["desglose"]["paso_5"] = (
        f"Subsidio al empleo = {subsidio}"
    )
    resultado["desglose"]["paso_6"] = (
        f"ISR a retener = {isr_causado} - {subsidio} = {isr_a_pagar:.2f}"
    )
    resultado["notas"].append("Incluye subsidio para el empleo (Art. 10 transitorio LISR)")

    return resultado


def calcular_isr_arrendamiento(
    ingreso_mensual: float,
    deducciones: float = 0.0,
    usar_deduccion_ciega: bool = True,
) -> dict:
    """
    Calcula ISR para arrendamiento.
    Opcion 1: Deduccion ciega del 35% (sin comprobantes).
    Opcion 2: Deducciones reales (con comprobantes).
    """
    if usar_deduccion_ciega:
        deduccion = ingreso_mensual * 0.35
        nota_deduccion = "Deduccion ciega del 35% (Art. 115 LISR)"
    else:
        deduccion = deducciones
        nota_deduccion = "Deducciones reales con comprobantes"

    resultado = calcular_isr_regimen_general(
        ingreso=ingreso_mensual,
        periodo="mensual",
        deducciones=deduccion,
    )
    resultado["resultado"]["regimen_usado"] = "arrendamiento"
    resultado["notas"].append(nota_deduccion)
    resultado["desglose"]["deduccion_aplicada"] = (
        f"Deduccion: {deduccion:.2f} ({'ciega 35%' if usar_deduccion_ciega else 'real'})"
    )

    return resultado


def calcular_isr_persona_moral(
    ingresos_acumulables: float,
    deducciones_autorizadas: float = 0.0,
    perdidas_ejercicios_anteriores: float = 0.0,
) -> dict:
    """
    Calcula ISR para personas morales (Art. 9 LISR).
    Tasa fija del 30% sobre la utilidad fiscal.
    """
    utilidad_fiscal = max(
        ingresos_acumulables - deducciones_autorizadas - perdidas_ejercicios_anteriores,
        0,
    )
    tasa = ISR_PERSONA_MORAL_TASA
    isr = utilidad_fiscal * (tasa / 100)

    return {
        "resultado": {
            "ingresos_acumulables": round(ingresos_acumulables, 2),
            "deducciones_autorizadas": round(deducciones_autorizadas, 2),
            "perdidas_anteriores": round(perdidas_ejercicios_anteriores, 2),
            "utilidad_fiscal": round(utilidad_fiscal, 2),
            "tasa_isr": tasa,
            "isr_a_pagar": round(isr, 2),
            "tasa_efectiva": round(
                (isr / ingresos_acumulables * 100) if ingresos_acumulables > 0 else 0, 2
            ),
        },
        "desglose": {
            "paso_1": (
                f"Utilidad fiscal = {ingresos_acumulables} - {deducciones_autorizadas} "
                f"- {perdidas_ejercicios_anteriores} = {utilidad_fiscal}"
            ),
            "paso_2": f"ISR = {utilidad_fiscal} x {tasa}% = {isr:.2f}",
        },
        "notas": [
            "Tasa ISR personas morales: 30% (Art. 9 LISR)",
            "Pagos provisionales mensuales a cuenta del ISR anual",
        ],
    }


def calcular_isr_persona_fisica(
    ingreso_mensual: float,
    regimen: str,
    periodo: str = "mensual",
    deducciones_autorizadas: float = 0.0,
    retencion_isr: float = 0.0,
) -> dict:
    """
    Funcion principal que delega al calculador correcto segun regimen.

    Args:
        regimen: Clave SAT ("626", "612", "605", "606", "625")
    """
    if regimen == "626":
        return calcular_isr_resico(ingreso_mensual, periodo)
    elif regimen == "605":
        return calcular_isr_sueldos(ingreso_mensual)
    elif regimen == "606":
        return calcular_isr_arrendamiento(
            ingreso_mensual, deducciones_autorizadas
        )
    else:
        # 612 (Actividades Empresariales) y otros
        return calcular_isr_regimen_general(
            ingreso_mensual, periodo, deducciones_autorizadas, retencion_isr
        )
