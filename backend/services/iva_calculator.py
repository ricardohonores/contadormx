"""
Servicio de calculo de IVA.

Fuente: Ley del Impuesto al Valor Agregado (LIVA) vigente 2026.
"""

from fiscal_data.iva_rates import (
    IVA_TASA_FRONTERA,
    IVA_TASA_GENERAL,
    IVA_TASA_CERO,
)


def calcular_iva(
    monto_operacion: float,
    tipo_operacion: str = "gravada",
    iva_acreditable: float = 0.0,
    zona_fronteriza: bool = False,
) -> dict:
    """
    Calcula el IVA de una operacion.

    Args:
        monto_operacion: Monto base de la operacion (sin IVA).
        tipo_operacion: "gravada", "exenta" o "tasa_cero".
        iva_acreditable: IVA pagado en gastos/compras (acreditable).
        zona_fronteriza: True si la operacion es en zona fronteriza (8%).

    Returns:
        Dict con IVA trasladado, acreditable y a pagar.
    """
    if tipo_operacion == "exenta":
        tasa = 0.0
        iva_trasladado = 0.0
    elif tipo_operacion == "tasa_cero":
        tasa = IVA_TASA_CERO
        iva_trasladado = 0.0
    else:
        tasa = IVA_TASA_FRONTERA if zona_fronteriza else IVA_TASA_GENERAL
        iva_trasladado = monto_operacion * (tasa / 100)

    iva_a_pagar = iva_trasladado - iva_acreditable
    monto_total = monto_operacion + iva_trasladado

    notas = []
    if tipo_operacion == "tasa_cero":
        notas.append(
            "Operacion a tasa 0%: puede generar saldo a favor de IVA "
            "si tiene IVA acreditable"
        )
    if tipo_operacion == "exenta":
        notas.append(
            "Operacion exenta: no genera IVA trasladado ni derecho a "
            "acreditar IVA de gastos relacionados"
        )
    if iva_a_pagar < 0:
        notas.append(
            f"Saldo a favor de IVA: ${abs(iva_a_pagar):,.2f}. "
            "Puede solicitar devolucion o acreditar en meses siguientes."
        )

    return {
        "monto_operacion": round(monto_operacion, 2),
        "tasa_aplicada": tasa,
        "iva_trasladado": round(iva_trasladado, 2),
        "iva_acreditable": round(iva_acreditable, 2),
        "iva_a_pagar": round(iva_a_pagar, 2),
        "monto_total_con_iva": round(monto_total, 2),
        "tipo_operacion": tipo_operacion,
        "zona_fronteriza": zona_fronteriza,
        "desglose": {
            "paso_1": f"Base gravable = ${monto_operacion:,.2f}",
            "paso_2": f"IVA trasladado = ${monto_operacion:,.2f} x {tasa}% = ${iva_trasladado:,.2f}",
            "paso_3": f"IVA acreditable (pagado en gastos) = ${iva_acreditable:,.2f}",
            "paso_4": f"IVA a pagar = ${iva_trasladado:,.2f} - ${iva_acreditable:,.2f} = ${iva_a_pagar:,.2f}",
        },
        "notas": notas,
    }
