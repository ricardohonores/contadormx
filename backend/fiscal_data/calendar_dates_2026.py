"""
Calendario fiscal obligatorio Mexico 2026.

Fuente: SAT, Resolucion Miscelanea Fiscal 2026, Calendario de obligaciones.
"""

from datetime import date

# Declaraciones mensuales ISR/IVA - dia 17 de cada mes (o siguiente habil)
DECLARACIONES_MENSUALES_2026 = [
    {"fecha": date(2026, 1, 19), "periodo": "Diciembre 2025", "tipo": "declaracion_mensual"},
    {"fecha": date(2026, 2, 17), "periodo": "Enero 2026", "tipo": "declaracion_mensual"},
    {"fecha": date(2026, 3, 17), "periodo": "Febrero 2026", "tipo": "declaracion_mensual"},
    {"fecha": date(2026, 4, 17), "periodo": "Marzo 2026", "tipo": "declaracion_mensual"},
    {"fecha": date(2026, 5, 18), "periodo": "Abril 2026", "tipo": "declaracion_mensual"},
    {"fecha": date(2026, 6, 17), "periodo": "Mayo 2026", "tipo": "declaracion_mensual"},
    {"fecha": date(2026, 7, 17), "periodo": "Junio 2026", "tipo": "declaracion_mensual"},
    {"fecha": date(2026, 8, 17), "periodo": "Julio 2026", "tipo": "declaracion_mensual"},
    {"fecha": date(2026, 9, 17), "periodo": "Agosto 2026", "tipo": "declaracion_mensual"},
    {"fecha": date(2026, 10, 19), "periodo": "Septiembre 2026", "tipo": "declaracion_mensual"},
    {"fecha": date(2026, 11, 17), "periodo": "Octubre 2026", "tipo": "declaracion_mensual"},
    {"fecha": date(2026, 12, 17), "periodo": "Noviembre 2026", "tipo": "declaracion_mensual"},
]

# Declaraciones anuales
DECLARACIONES_ANUALES_2026 = [
    {
        "fecha": date(2026, 2, 16),
        "titulo": "Declaracion anual PM sin fines de lucro (ejercicio 2025)",
        "tipo": "declaracion_anual",
        "regimenes": ["603"],
        "tipo_persona": "moral",
    },
    {
        "fecha": date(2026, 3, 31),
        "titulo": "Declaracion anual personas morales (ejercicio 2025)",
        "tipo": "declaracion_anual",
        "regimenes": ["601", "626", "620"],
        "tipo_persona": "moral",
    },
    {
        "fecha": date(2026, 4, 30),
        "titulo": "Declaracion anual personas fisicas (ejercicio 2025)",
        "tipo": "declaracion_anual",
        "regimenes": ["626", "612", "605", "606", "625"],
        "tipo_persona": "fisica",
    },
]

# Pagos bimestrales IMSS (fechas limite para patrones)
PAGOS_IMSS_2026 = [
    {"fecha": date(2026, 1, 19), "periodo": "Diciembre 2025", "tipo": "pago_imss"},
    {"fecha": date(2026, 2, 17), "periodo": "Enero 2026", "tipo": "pago_imss"},
    {"fecha": date(2026, 3, 17), "periodo": "Febrero 2026", "tipo": "pago_imss"},
    {"fecha": date(2026, 4, 17), "periodo": "Marzo 2026", "tipo": "pago_imss"},
    {"fecha": date(2026, 5, 18), "periodo": "Abril 2026", "tipo": "pago_imss"},
    {"fecha": date(2026, 6, 17), "periodo": "Mayo 2026", "tipo": "pago_imss"},
    {"fecha": date(2026, 7, 17), "periodo": "Junio 2026", "tipo": "pago_imss"},
    {"fecha": date(2026, 8, 17), "periodo": "Julio 2026", "tipo": "pago_imss"},
    {"fecha": date(2026, 9, 17), "periodo": "Agosto 2026", "tipo": "pago_imss"},
    {"fecha": date(2026, 10, 19), "periodo": "Septiembre 2026", "tipo": "pago_imss"},
    {"fecha": date(2026, 11, 17), "periodo": "Octubre 2026", "tipo": "pago_imss"},
    {"fecha": date(2026, 12, 17), "periodo": "Noviembre 2026", "tipo": "pago_imss"},
]

# Otras obligaciones importantes
OTRAS_OBLIGACIONES_2026 = [
    {
        "fecha": date(2026, 2, 15),
        "titulo": "Declaracion informativa de retenciones (constancias)",
        "tipo": "informativa",
        "regimenes": ["601", "612"],
        "tipo_persona": "ambos",
    },
    {
        "fecha": date(2026, 2, 28),
        "titulo": "Aviso de opcion para tributar en RESICO (cambio de regimen)",
        "tipo": "informativa",
        "regimenes": ["626"],
        "tipo_persona": "ambos",
    },
    {
        "fecha": date(2026, 3, 31),
        "titulo": "PTU - Determinar utilidades a repartir",
        "tipo": "ptu",
        "regimenes": ["601", "626"],
        "tipo_persona": "moral",
    },
    {
        "fecha": date(2026, 5, 30),
        "titulo": "PTU - Fecha limite de pago a trabajadores",
        "tipo": "ptu",
        "regimenes": ["601", "626"],
        "tipo_persona": "moral",
    },
]

# Dias inhabiles SAT 2026
DIAS_INHABILES_2026 = [
    date(2026, 1, 1),   # Ano Nuevo
    date(2026, 2, 2),   # Constitucion (primer lunes)
    date(2026, 3, 16),  # Natalicio de Benito Juarez (tercer lunes)
    date(2026, 4, 2),   # Jueves Santo
    date(2026, 4, 3),   # Viernes Santo
    date(2026, 5, 1),   # Dia del Trabajo
    date(2026, 9, 16),  # Independencia
    date(2026, 11, 16), # Revolucion (tercer lunes)
    date(2026, 12, 25), # Navidad
]

# Periodo vacacional SAT (dias inhabiles)
VACACIONES_SAT_2026 = {
    "semana_santa": (date(2026, 3, 30), date(2026, 4, 10)),
    "julio": (date(2026, 7, 13), date(2026, 7, 24)),
    "diciembre": (date(2026, 12, 21), date(2027, 1, 1)),
}
