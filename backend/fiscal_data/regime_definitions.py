"""
Definiciones de regimenes fiscales del SAT Mexico 2026.

Fuente: SAT - Catalogo de regimenes fiscales.
"""

REGIMENES_PERSONA_FISICA = {
    "626": {
        "clave": "626",
        "nombre": "Regimen Simplificado de Confianza (RESICO)",
        "descripcion": (
            "Para personas fisicas con ingresos hasta $3.5 millones anuales. "
            "Tasas del 1% al 2.5% sobre ingresos cobrados, sin deducciones."
        ),
        "limite_ingresos_anual": 3_500_000.00,
        "permite_deducciones": False,
        "actividades": [
            "Actividades empresariales",
            "Servicios profesionales (honorarios)",
            "Arrendamiento",
            "Actividades agropecuarias, pesqueras y silvicolas",
        ],
        "obligaciones": [
            "Emitir CFDI por ingresos",
            "Presentar declaracion mensual (pago definitivo)",
            "Contar con e.firma vigente",
            "Buzón Tributario habilitado",
        ],
        "requisitos": [
            "Estar al corriente en obligaciones fiscales",
            "Contar con e.firma vigente",
            "No estar en lista negra del SAT (Art. 69-B CFF)",
            "No tener ingresos como socio o accionista",
        ],
        "ventajas": [
            "Tasas muy bajas (1% a 2.5%)",
            "Calculo automatico de impuestos",
            "No requiere contabilidad electronica",
            "Declaracion anual simplificada",
        ],
        "desventajas": [
            "No permite deducir gastos",
            "Limite de $3.5M de ingresos",
            "Si incumples, te sacan al regimen general",
        ],
    },
    "612": {
        "clave": "612",
        "nombre": "Actividades Empresariales y Profesionales",
        "descripcion": (
            "Para quienes realizan actividades comerciales, industriales o "
            "prestan servicios profesionales independientes. Sin tope de ingresos."
        ),
        "limite_ingresos_anual": None,
        "permite_deducciones": True,
        "actividades": [
            "Comercio",
            "Industria",
            "Servicios profesionales (honorarios)",
            "Actividades empresariales en general",
        ],
        "obligaciones": [
            "Emitir CFDI",
            "Llevar contabilidad electronica",
            "Presentar declaraciones provisionales mensuales",
            "Declaracion anual en abril",
            "Declaracion informativa de operaciones con terceros (DIOT)",
        ],
        "requisitos": [
            "Inscripcion en RFC",
            "e.firma",
            "Contabilidad electronica",
        ],
        "ventajas": [
            "Sin limite de ingresos",
            "Permite deducciones autorizadas",
            "Puede acumular perdidas fiscales",
        ],
        "desventajas": [
            "Tasas de ISR hasta 35% (progresivas)",
            "Mayor carga administrativa",
            "Requiere contabilidad electronica",
        ],
    },
    "605": {
        "clave": "605",
        "nombre": "Sueldos y Salarios",
        "descripcion": (
            "Para empleados que reciben ingresos por la prestacion de un "
            "servicio personal subordinado (relacion laboral)."
        ),
        "limite_ingresos_anual": None,
        "permite_deducciones": True,
        "actividades": ["Trabajo subordinado (empleo formal)"],
        "obligaciones": [
            "El patron retiene y entera ISR",
            "Declaracion anual (si aplica)",
        ],
        "requisitos": ["RFC con situacion fiscal activa"],
        "ventajas": [
            "El patron se encarga de la retencion",
            "Subsidio para el empleo en salarios bajos",
            "Deducciones personales en declaracion anual",
        ],
        "desventajas": [
            "No puede deducir gastos de la actividad",
            "Depende del patron para el correcto entero",
        ],
    },
    "606": {
        "clave": "606",
        "nombre": "Arrendamiento",
        "descripcion": (
            "Para quienes obtienen ingresos por otorgar el uso o goce "
            "temporal de bienes inmuebles (renta de propiedades)."
        ),
        "limite_ingresos_anual": None,
        "permite_deducciones": True,
        "actividades": [
            "Renta de inmuebles habitacionales",
            "Renta de inmuebles comerciales",
            "Renta de terrenos",
        ],
        "obligaciones": [
            "Emitir CFDI",
            "Declaraciones provisionales mensuales",
            "Declaracion anual en abril",
        ],
        "requisitos": ["RFC", "e.firma"],
        "ventajas": [
            "Deduccion ciega del 35% sin comprobantes",
            "O deduccion de gastos reales con comprobantes",
            "Puede optar por RESICO si cumple requisitos",
        ],
        "desventajas": [
            "ISR progresivo si no esta en RESICO",
            "Retencion del 10% por personas morales",
        ],
    },
    "625": {
        "clave": "625",
        "nombre": "Plataformas Tecnologicas (Digitales)",
        "descripcion": (
            "Para quienes obtienen ingresos a traves de plataformas digitales "
            "(Uber, Rappi, Mercado Libre, Amazon, etc.)."
        ),
        "limite_ingresos_anual": None,
        "permite_deducciones": False,
        "actividades": [
            "Transporte (Uber, DiDi, etc.)",
            "Hospedaje (Airbnb)",
            "Venta de bienes (Mercado Libre, Amazon)",
            "Servicios digitales",
        ],
        "obligaciones": [
            "La plataforma retiene ISR e IVA",
            "Declaracion mensual informativa",
            "Declaracion anual",
        ],
        "requisitos": ["RFC actualizado ante la plataforma"],
        "ventajas": [
            "La plataforma retiene impuestos",
            "Tasas de retencion fijas",
            "Puede optar por pago definitivo",
        ],
        "desventajas": [
            "Retencion ISR 2.5% (20% sin RFC actualizado)",
            "Retencion IVA 8%",
            "Sin deducciones si opta por pago definitivo",
        ],
    },
}

REGIMENES_PERSONA_MORAL = {
    "601": {
        "clave": "601",
        "nombre": "Regimen General de Ley",
        "descripcion": (
            "Para la mayoria de empresas constituidas legalmente con fines de "
            "lucro. Tasa fija de ISR del 30% sobre la utilidad fiscal."
        ),
        "limite_ingresos_anual": None,
        "tasa_isr": 30.0,
        "obligaciones": [
            "Contabilidad electronica",
            "CFDI por todas las operaciones",
            "Declaraciones provisionales mensuales",
            "Declaracion anual (marzo)",
            "DIOT mensual",
            "Dictamen fiscal (si aplica)",
        ],
        "ventajas": [
            "Sin limite de ingresos",
            "Deducciones autorizadas completas",
            "Puede acumular perdidas fiscales hasta 10 anos",
        ],
        "desventajas": [
            "Tasa ISR 30% sobre utilidad",
            "Mayor carga administrativa",
            "Requiere contador",
        ],
    },
    "626": {
        "clave": "626",
        "nombre": "RESICO Personas Morales",
        "descripcion": (
            "Para empresas con ingresos anuales menores a $35 millones. "
            "Acumulan ingresos al cobro y deducen al pago."
        ),
        "limite_ingresos_anual": 35_000_000.00,
        "tasa_isr": 30.0,
        "obligaciones": [
            "CFDI",
            "Declaraciones provisionales mensuales",
            "Declaracion anual (marzo)",
        ],
        "ventajas": [
            "Acumulacion de ingresos al cobro (flujo de efectivo)",
            "Deduccion al momento del pago",
            "Menor carga administrativa que general",
        ],
        "desventajas": [
            "Limite $35M de ingresos",
            "Misma tasa ISR 30%",
            "No aplica para todos los giros",
        ],
    },
    "603": {
        "clave": "603",
        "nombre": "Personas Morales con Fines No Lucrativos",
        "descripcion": (
            "Para asociaciones civiles, sindicatos, partidos politicos y "
            "organizaciones sin fines de lucro."
        ),
        "limite_ingresos_anual": None,
        "tasa_isr": 0.0,
        "obligaciones": [
            "Declaracion anual (febrero)",
            "CFDI",
            "Informativa de ingresos y egresos",
        ],
        "ventajas": [
            "Exentos de ISR (en la mayoria de ingresos)",
            "Pueden recibir donativos deducibles (si estan autorizadas)",
        ],
        "desventajas": [
            "Restricciones en actividades lucrativas",
            "Remanente distribuible si causa ISR a socios",
        ],
    },
    "620": {
        "clave": "620",
        "nombre": "Actividades Agricolas, Ganaderas, Silvicolas y Pesqueras",
        "descripcion": (
            "Para personas morales dedicadas exclusivamente a actividades del "
            "sector primario."
        ),
        "limite_ingresos_anual": None,
        "tasa_isr": 30.0,
        "obligaciones": [
            "CFDI",
            "Declaraciones mensuales",
            "Declaracion anual (marzo)",
        ],
        "ventajas": [
            "Reduccion del 30% del ISR causado",
            "Exencion hasta cierto nivel de ingresos",
            "Facilidades administrativas",
        ],
        "desventajas": [
            "Solo para actividades del sector primario",
            "Regulaciones especificas de SADER",
        ],
    },
}
