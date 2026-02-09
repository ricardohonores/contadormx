"""
Limites de deducciones fiscales Mexico 2026.

Fuente: Art. 151 LISR y disposiciones vigentes.
"""

from fiscal_data.uma_values import UMA_ANUAL_2026

# Limite global deducciones personales
# Menor entre: 15% del ingreso anual O 5 veces la UMA anual
LIMITE_DEDUCCIONES_PORCENTAJE = 15.0  # % del ingreso anual
LIMITE_DEDUCCIONES_UMA_VECES = 5
LIMITE_DEDUCCIONES_UMA_MONTO = UMA_ANUAL_2026 * LIMITE_DEDUCCIONES_UMA_VECES

# Deducciones personales (Art. 151 LISR)
DEDUCCIONES_PERSONALES = {
    "medicos": {
        "nombre": "Honorarios medicos, dentales y gastos hospitalarios",
        "limite": "Sujeta al limite global",
        "aplica_limite_global": True,
        "requisitos": [
            "Pagados mediante transferencia, cheque o tarjeta",
            "Factura (CFDI)",
        ],
    },
    "funerarios": {
        "nombre": "Gastos funerarios",
        "limite": "Hasta 1 UMA anual",
        "monto_limite": UMA_ANUAL_2026,
        "aplica_limite_global": True,
    },
    "donativos": {
        "nombre": "Donativos",
        "limite": "Hasta 7% del ingreso acumulable del ano anterior",
        "aplica_limite_global": True,
    },
    "intereses_hipotecarios": {
        "nombre": "Intereses reales por creditos hipotecarios (casa habitacion)",
        "limite": "Sobre creditos hasta 750,000 UDIS",
        "aplica_limite_global": False,
    },
    "aportaciones_retiro": {
        "nombre": "Aportaciones complementarias de retiro (Afore)",
        "limite": "Hasta 10% del ingreso acumulable, sin exceder 5 UMA anuales",
        "aplica_limite_global": False,
    },
    "seguros_gastos_medicos": {
        "nombre": "Primas de seguros de gastos medicos",
        "limite": "Sujeta al limite global",
        "aplica_limite_global": True,
    },
    "transporte_escolar": {
        "nombre": "Transporte escolar obligatorio",
        "limite": "Sujeta al limite global",
        "aplica_limite_global": True,
    },
    "colegiaturas": {
        "nombre": "Colegiaturas",
        "aplica_limite_global": False,
        "limites_por_nivel": {
            "preescolar": 14_200.00,
            "primaria": 12_900.00,
            "secundaria": 19_900.00,
            "profesional_tecnico": 17_100.00,
            "bachillerato": 24_500.00,
        },
    },
}

# Deducciones autorizadas para actividades empresariales (Art. 103 LISR)
DEDUCCIONES_EMPRESARIALES = [
    "Devoluciones, descuentos y bonificaciones",
    "Costo de lo vendido o adquisiciones de mercancias",
    "Gastos estrictamente indispensables para la actividad",
    "Inversiones (depreciacion de activos fijos)",
    "Intereses pagados por prestamos utilizados en la actividad",
    "Cuotas patronales al IMSS",
    "Sueldos y salarios",
    "Pagos por arrendamiento del local",
    "Impuestos locales por actividad empresarial",
]

# Deduccion ciega arrendamiento (Art. 115 LISR)
DEDUCCION_CIEGA_ARRENDAMIENTO = 35.0  # % del ingreso
