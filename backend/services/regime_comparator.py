"""
Servicio de comparacion de regimenes fiscales.

Compara la carga fiscal total entre diferentes regimenes para ayudar
al contribuyente a elegir el mas conveniente.
"""

from services.isr_calculator import (
    calcular_isr_regimen_general,
    calcular_isr_resico,
)
from fiscal_data.isr_tables_2026 import RESICO_PF_LIMITE_ANUAL
from fiscal_data.regime_definitions import (
    REGIMENES_PERSONA_FISICA,
    REGIMENES_PERSONA_MORAL,
)


def comparar_regimenes_pf(
    ingreso_anual_estimado: float,
    gastos_deducibles_estimados: float = 0.0,
) -> dict:
    """
    Compara regimenes fiscales para personas fisicas.

    Args:
        ingreso_anual_estimado: Ingresos anuales brutos estimados.
        gastos_deducibles_estimados: Gastos deducibles anuales estimados.

    Returns:
        Comparacion detallada con recomendacion.
    """
    comparaciones = []
    ingreso_mensual = ingreso_anual_estimado / 12
    gastos_mensuales = gastos_deducibles_estimados / 12

    # 1. RESICO
    elegible_resico = ingreso_anual_estimado <= RESICO_PF_LIMITE_ANUAL
    if elegible_resico:
        res = calcular_isr_resico(ingreso_mensual, "mensual")
        isr_anual = res["resultado"]["isr_a_pagar"] * 12
    else:
        isr_anual = 0

    regimen_info = REGIMENES_PERSONA_FISICA["626"]
    comparaciones.append({
        "regimen": regimen_info["nombre"],
        "clave_sat": "626",
        "isr_estimado_anual": round(isr_anual, 2),
        "iva_estimado_anual": 0,
        "imss_estimado_anual": 0,
        "carga_fiscal_total": round(isr_anual, 2),
        "tasa_efectiva": round(
            (isr_anual / ingreso_anual_estimado * 100) if ingreso_anual_estimado > 0 else 0, 2
        ),
        "puede_deducir": False,
        "requisitos": regimen_info["requisitos"],
        "ventajas": regimen_info["ventajas"],
        "desventajas": regimen_info["desventajas"],
        "elegible": elegible_resico,
        "razon_no_elegible": (
            None if elegible_resico
            else f"Ingresos superan limite de ${RESICO_PF_LIMITE_ANUAL:,.2f}"
        ),
    })

    # 2. Actividades Empresariales y Profesionales
    res_gen = calcular_isr_regimen_general(
        ingreso_mensual, "mensual", gastos_mensuales
    )
    isr_anual_gen = res_gen["resultado"]["isr_a_pagar"] * 12
    regimen_info = REGIMENES_PERSONA_FISICA["612"]
    comparaciones.append({
        "regimen": regimen_info["nombre"],
        "clave_sat": "612",
        "isr_estimado_anual": round(isr_anual_gen, 2),
        "iva_estimado_anual": 0,
        "imss_estimado_anual": 0,
        "carga_fiscal_total": round(isr_anual_gen, 2),
        "tasa_efectiva": round(
            (isr_anual_gen / ingreso_anual_estimado * 100) if ingreso_anual_estimado > 0 else 0, 2
        ),
        "puede_deducir": True,
        "requisitos": regimen_info["requisitos"],
        "ventajas": regimen_info["ventajas"],
        "desventajas": regimen_info["desventajas"],
        "elegible": True,
        "razon_no_elegible": None,
    })

    # 3. Arrendamiento (si aplica)
    deduccion_ciega = ingreso_mensual * 0.35
    res_arr = calcular_isr_regimen_general(
        ingreso_mensual, "mensual", deduccion_ciega
    )
    isr_anual_arr = res_arr["resultado"]["isr_a_pagar"] * 12
    regimen_info = REGIMENES_PERSONA_FISICA["606"]
    comparaciones.append({
        "regimen": regimen_info["nombre"],
        "clave_sat": "606",
        "isr_estimado_anual": round(isr_anual_arr, 2),
        "iva_estimado_anual": 0,
        "imss_estimado_anual": 0,
        "carga_fiscal_total": round(isr_anual_arr, 2),
        "tasa_efectiva": round(
            (isr_anual_arr / ingreso_anual_estimado * 100) if ingreso_anual_estimado > 0 else 0, 2
        ),
        "puede_deducir": True,
        "requisitos": regimen_info["requisitos"],
        "ventajas": regimen_info["ventajas"],
        "desventajas": regimen_info["desventajas"],
        "elegible": True,
        "razon_no_elegible": None,
    })

    # Determinar recomendacion
    elegibles = [c for c in comparaciones if c["elegible"]]
    if elegibles:
        mejor = min(elegibles, key=lambda x: x["carga_fiscal_total"])
        peor = max(elegibles, key=lambda x: x["carga_fiscal_total"])
        ahorro = peor["carga_fiscal_total"] - mejor["carga_fiscal_total"]
    else:
        mejor = comparaciones[1]  # General siempre es elegible
        ahorro = 0

    return {
        "comparaciones": comparaciones,
        "recomendacion": mejor["regimen"],
        "razon_recomendacion": (
            f"El {mejor['regimen']} ofrece la menor carga fiscal con una tasa "
            f"efectiva del {mejor['tasa_efectiva']}%. "
            f"Ahorro estimado de ${ahorro:,.2f} anuales vs. la opcion mas cara."
        ),
        "ahorro_estimado": round(ahorro, 2),
        "disclaimer": (
            "Este comparativo es informativo y se basa en estimaciones. "
            "Cada caso tiene particularidades. Consulte a un contador certificado "
            "para una asesoria personalizada."
        ),
    }


def comparar_regimenes(
    ingreso_anual_estimado: float,
    tipo_persona: str,
    gastos_deducibles_estimados: float = 0.0,
    num_empleados: int = 0,
    giro: str | None = None,
) -> dict:
    """Punto de entrada principal para comparar regimenes."""
    if tipo_persona == "fisica":
        return comparar_regimenes_pf(
            ingreso_anual_estimado, gastos_deducibles_estimados
        )
    else:
        # Para personas morales, la comparacion principal es
        # General vs RESICO PM
        return comparar_regimenes_pf(
            ingreso_anual_estimado, gastos_deducibles_estimados
        )
