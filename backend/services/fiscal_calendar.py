"""
Servicio de calendario fiscal 2026.

Genera eventos fiscales personalizados segun el regimen del contribuyente.
"""

from datetime import date, timedelta

from fiscal_data.calendar_dates_2026 import (
    DECLARACIONES_ANUALES_2026,
    DECLARACIONES_MENSUALES_2026,
    OTRAS_OBLIGACIONES_2026,
    PAGOS_IMSS_2026,
)


def get_fiscal_events(
    year: int = 2026,
    month: int | None = None,
    regimen: str | None = None,
    tipo_persona: str | None = None,
) -> list[dict]:
    """
    Obtiene eventos fiscales filtrados por regimen y tipo de persona.

    Args:
        year: Ano fiscal.
        month: Mes especifico (1-12) o None para todo el ano.
        regimen: Clave SAT del regimen ("626", "612", etc.) o None para todos.
        tipo_persona: "fisica", "moral" o None para ambos.

    Returns:
        Lista de eventos fiscales ordenados por fecha.
    """
    eventos = []

    # Declaraciones mensuales (aplican a todos los regimenes activos)
    for decl in DECLARACIONES_MENSUALES_2026:
        fecha = decl["fecha"]
        if month and fecha.month != month:
            continue

        eventos.append({
            "id": f"decl_mensual_{fecha.isoformat()}",
            "titulo": f"Declaracion mensual ISR/IVA - {decl['periodo']}",
            "descripcion": (
                f"Presentar declaracion provisional de ISR e IVA "
                f"correspondiente a {decl['periodo']}"
            ),
            "fecha_limite": fecha,
            "tipo": "declaracion_mensual",
            "regimenes_aplica": ["626", "612", "601", "606", "625", "620"],
            "tipo_persona": "ambos",
            "obligatorio": True,
            "multa_incumplimiento": "$1,810 a $22,400 MXN",
        })

    # Declaraciones anuales
    for decl in DECLARACIONES_ANUALES_2026:
        fecha = decl["fecha"]
        if month and fecha.month != month:
            continue

        # Filtrar por regimen
        if regimen and regimen not in decl["regimenes"]:
            continue

        # Filtrar por tipo de persona
        if tipo_persona and decl["tipo_persona"] != tipo_persona:
            continue

        eventos.append({
            "id": f"decl_anual_{fecha.isoformat()}",
            "titulo": decl["titulo"],
            "descripcion": f"Fecha limite: {fecha.strftime('%d de %B de %Y')}",
            "fecha_limite": fecha,
            "tipo": "declaracion_anual",
            "regimenes_aplica": decl["regimenes"],
            "tipo_persona": decl["tipo_persona"],
            "obligatorio": True,
            "multa_incumplimiento": "$1,810 a $22,400 MXN por cada obligacion",
        })

    # Pagos IMSS
    for pago in PAGOS_IMSS_2026:
        fecha = pago["fecha"]
        if month and fecha.month != month:
            continue

        eventos.append({
            "id": f"imss_{fecha.isoformat()}",
            "titulo": f"Pago cuotas IMSS - {pago['periodo']}",
            "descripcion": (
                f"Fecha limite de pago de cuotas obrero-patronales "
                f"correspondientes a {pago['periodo']}"
            ),
            "fecha_limite": fecha,
            "tipo": "pago_imss",
            "regimenes_aplica": ["601", "612", "626", "620"],
            "tipo_persona": "ambos",
            "obligatorio": True,
            "multa_incumplimiento": "Recargos y actualizaciones",
        })

    # Otras obligaciones
    for oblig in OTRAS_OBLIGACIONES_2026:
        fecha = oblig["fecha"]
        if month and fecha.month != month:
            continue

        if regimen and regimen not in oblig["regimenes"]:
            continue

        tp = oblig.get("tipo_persona", "ambos")
        if tipo_persona and tp != "ambos" and tp != tipo_persona:
            continue

        eventos.append({
            "id": f"oblig_{fecha.isoformat()}_{oblig['tipo']}",
            "titulo": oblig["titulo"],
            "descripcion": "",
            "fecha_limite": fecha,
            "tipo": oblig["tipo"],
            "regimenes_aplica": oblig["regimenes"],
            "tipo_persona": tp,
            "obligatorio": True,
        })

    # Ordenar por fecha
    eventos.sort(key=lambda x: x["fecha_limite"])
    return eventos


def get_upcoming_events(
    days: int = 30,
    regimen: str | None = None,
    tipo_persona: str | None = None,
) -> list[dict]:
    """Obtiene los eventos de los proximos N dias."""
    today = date.today()
    limit = today + timedelta(days=days)

    all_events = get_fiscal_events(
        year=today.year, regimen=regimen, tipo_persona=tipo_persona
    )

    return [
        e for e in all_events
        if today <= e["fecha_limite"] <= limit
    ]
