"""
Tipos de sociedades mercantiles en Mexico 2026.

Fuente: Ley General de Sociedades Mercantiles (LGSM).
"""

SOCIEDADES_MERCANTILES = {
    "SA": {
        "nombre_corto": "SA",
        "nombre_completo": "Sociedad Anonima",
        "capital_minimo": 50_000.00,
        "socios_minimos": 2,
        "socios_maximos": None,
        "responsabilidad": "Limitada al capital aportado",
        "constitucion": "Ante notario publico",
        "descripcion": (
            "Capital dividido en acciones. Los accionistas responden solo "
            "hasta el monto de sus aportaciones. Ideal para empresas medianas "
            "y grandes que buscan captar inversion."
        ),
        "ventajas": [
            "Responsabilidad limitada de accionistas",
            "Facilidad para transmitir acciones",
            "Puede cotizar en bolsa (como SAB)",
            "Estructura corporativa clara",
        ],
        "desventajas": [
            "Capital minimo $50,000",
            "Requiere notario para constitucion",
            "Asamblea de accionistas obligatoria",
            "Mayor costo de constitucion",
        ],
        "ideal_para": [
            "Empresas medianas y grandes",
            "Negocios que buscan inversionistas",
            "Empresas con multiples socios",
        ],
    },
    "SAPI": {
        "nombre_corto": "SAPI",
        "nombre_completo": "Sociedad Anonima Promotora de Inversion",
        "capital_minimo": 50_000.00,
        "socios_minimos": 2,
        "socios_maximos": None,
        "responsabilidad": "Limitada al capital aportado",
        "constitucion": "Ante notario publico",
        "descripcion": (
            "Variante de la SA con mayor flexibilidad en gobierno corporativo. "
            "Protege socios minoritarios y facilita la entrada de inversionistas."
        ),
        "ventajas": [
            "Mayor flexibilidad corporativa",
            "Proteccion a socios minoritarios (desde 10%)",
            "Ideal para startups y venture capital",
            "Clausulas de salida (tag along, drag along)",
            "Permite clases de acciones diferenciadas",
        ],
        "desventajas": [
            "Capital minimo $50,000",
            "Requiere notario",
            "Mas compleja de administrar",
        ],
        "ideal_para": [
            "Startups que buscan inversion",
            "Empresas de tecnologia",
            "Negocios con inversionistas angel o fondos",
        ],
    },
    "SAS": {
        "nombre_corto": "SAS",
        "nombre_completo": "Sociedad por Acciones Simplificada",
        "capital_minimo": 1.00,
        "socios_minimos": 1,
        "socios_maximos": None,
        "responsabilidad": "Limitada al capital aportado",
        "constitucion": "Electronica (portal de la SE)",
        "tope_ingresos": 7_076_469.38,
        "descripcion": (
            "Unica sociedad que se constituye por medios electronicos, sin "
            "necesidad de notario. Ideal para emprendedores que inician."
        ),
        "ventajas": [
            "Constitucion 100% en linea (gratis)",
            "Sin capital minimo real",
            "Un solo socio es suficiente",
            "Operacion rapida",
            "Sin costo de notario",
        ],
        "desventajas": [
            "Tope de ingresos anuales ~$7M",
            "Si supera el tope, debe transformarse en otra sociedad",
            "Menos opciones de gobierno corporativo",
            "No puede tener socios personas morales",
        ],
        "ideal_para": [
            "Emprendedores individuales",
            "Freelancers que quieren formalizar",
            "Negocios pequenos en etapa inicial",
            "Pruebas de concepto (MVP)",
        ],
    },
    "SRL": {
        "nombre_corto": "S. de R.L.",
        "nombre_completo": "Sociedad de Responsabilidad Limitada",
        "capital_minimo": 3_000.00,
        "socios_minimos": 2,
        "socios_maximos": 50,
        "responsabilidad": "Limitada al capital aportado",
        "constitucion": "Ante notario publico",
        "descripcion": (
            "Capital dividido en partes sociales (no acciones). Los socios "
            "responden solo por sus aportaciones. Maximo 50 socios."
        ),
        "ventajas": [
            "Capital minimo bajo ($3,000)",
            "Responsabilidad limitada",
            "Estructura mas sencilla que SA",
            "Buena para negocios familiares",
        ],
        "desventajas": [
            "Maximo 50 socios",
            "Partes sociales no se transmiten facilmente",
            "No puede cotizar en bolsa",
            "Requiere notario",
        ],
        "ideal_para": [
            "Negocios familiares",
            "PyMEs con pocos socios",
            "Consultorias y despachos",
        ],
    },
    "SC": {
        "nombre_corto": "S.C.",
        "nombre_completo": "Sociedad Civil",
        "capital_minimo": 0.00,
        "socios_minimos": 2,
        "socios_maximos": None,
        "responsabilidad": "Subsidiaria, ilimitada y solidaria",
        "constitucion": "Ante notario publico",
        "descripcion": (
            "Para quienes se unen para un fin comun de caracter economico "
            "pero no comercial (profesionistas)."
        ),
        "ventajas": [
            "Sin capital minimo",
            "Ideal para profesionistas asociados",
            "Constitucion sencilla",
        ],
        "desventajas": [
            "Responsabilidad ilimitada de socios",
            "No es mercantil (limitaciones comerciales)",
        ],
        "ideal_para": [
            "Despachos de abogados, contadores, medicos",
            "Asociaciones profesionales",
        ],
    },
}
