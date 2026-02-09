"""
Motor del wizard interactivo para recomendar tipo de sociedad
y regimen fiscal basado en el perfil del emprendedor.
"""

from fiscal_data.regime_definitions import (
    REGIMENES_PERSONA_FISICA,
    REGIMENES_PERSONA_MORAL,
)
from fiscal_data.society_types import SOCIEDADES_MERCANTILES


WIZARD_STEPS_PF = [
    {
        "step_number": 1,
        "total_steps": 8,
        "question": "Cual es el giro principal de tu negocio?",
        "description": "Selecciona la actividad economica principal.",
        "field_type": "select",
        "field_name": "giro",
        "options": [
            {"value": "comercio", "label": "Comercio (compra/venta de productos)"},
            {"value": "servicios", "label": "Servicios profesionales (consultoria, diseno, etc.)"},
            {"value": "tecnologia", "label": "Tecnologia / Software / Apps"},
            {"value": "alimentos", "label": "Alimentos y bebidas (restaurante, cafeteria)"},
            {"value": "manufactura", "label": "Manufactura / Produccion"},
            {"value": "arrendamiento", "label": "Renta de inmuebles"},
            {"value": "plataformas", "label": "Ventas por plataformas digitales"},
            {"value": "agropecuario", "label": "Agricultura, ganaderia, pesca"},
            {"value": "otro", "label": "Otro"},
        ],
    },
    {
        "step_number": 2,
        "total_steps": 8,
        "question": "Cuantos ingresos mensuales estimas tener?",
        "description": "Una estimacion aproximada nos ayuda a recomendar el mejor regimen.",
        "field_type": "select",
        "field_name": "ingreso_estimado",
        "options": [
            {"value": "hasta_25k", "label": "Hasta $25,000 mensuales"},
            {"value": "25k_50k", "label": "De $25,000 a $50,000"},
            {"value": "50k_100k", "label": "De $50,000 a $100,000"},
            {"value": "100k_300k", "label": "De $100,000 a $300,000"},
            {"value": "mas_300k", "label": "Mas de $300,000"},
        ],
    },
    {
        "step_number": 3,
        "total_steps": 8,
        "question": "Cuantos socios o accionistas tendran?",
        "description": "El numero de socios influye en el tipo de sociedad disponible.",
        "field_type": "select",
        "field_name": "num_socios",
        "options": [
            {"value": "1", "label": "Solo yo (1 persona)"},
            {"value": "2_5", "label": "De 2 a 5 socios"},
            {"value": "6_20", "label": "De 6 a 20 socios"},
            {"value": "mas_20", "label": "Mas de 20 socios"},
        ],
    },
    {
        "step_number": 4,
        "total_steps": 8,
        "question": "Planeas buscar inversion externa?",
        "description": "Si buscas inversionistas o fondos, necesitas una estructura que lo permita.",
        "field_type": "select",
        "field_name": "busca_inversion",
        "options": [
            {"value": "no", "label": "No, sera con recursos propios"},
            {"value": "posible", "label": "Posiblemente en el futuro"},
            {"value": "si", "label": "Si, buscare inversionistas / venture capital"},
        ],
    },
    {
        "step_number": 5,
        "total_steps": 8,
        "question": "Tendras empleados?",
        "description": "Si tendras trabajadores, hay obligaciones adicionales (IMSS, INFONAVIT).",
        "field_type": "select",
        "field_name": "tiene_empleados",
        "options": [
            {"value": "no", "label": "No, trabajare solo"},
            {"value": "1_5", "label": "De 1 a 5 empleados"},
            {"value": "6_20", "label": "De 6 a 20 empleados"},
            {"value": "mas_20", "label": "Mas de 20 empleados"},
        ],
    },
    {
        "step_number": 6,
        "total_steps": 8,
        "question": "Que tan importantes son las deducciones fiscales para ti?",
        "description": "Si tienes muchos gastos del negocio, las deducciones te convienen.",
        "field_type": "select",
        "field_name": "importancia_deducciones",
        "options": [
            {"value": "baja", "label": "Pocos gastos, prefiero simplicidad"},
            {"value": "media", "label": "Tengo algunos gastos deducibles"},
            {"value": "alta", "label": "Muchos gastos: renta, equipo, nomina, etc."},
        ],
    },
    {
        "step_number": 7,
        "total_steps": 8,
        "question": "Que tan rapido necesitas empezar a operar?",
        "description": "Algunas sociedades se constituyen mas rapido que otras.",
        "field_type": "select",
        "field_name": "urgencia",
        "options": [
            {"value": "inmediato", "label": "Lo antes posible (dias)"},
            {"value": "semanas", "label": "En las proximas semanas"},
            {"value": "meses", "label": "No tengo prisa, puedo esperar meses"},
        ],
    },
    {
        "step_number": 8,
        "total_steps": 8,
        "question": "Cual es tu presupuesto para constituir la empresa?",
        "description": "El costo de constitucion varia segun el tipo de sociedad.",
        "field_type": "select",
        "field_name": "presupuesto_constitucion",
        "options": [
            {"value": "gratis", "label": "Lo menos posible (gratis o casi)"},
            {"value": "bajo", "label": "Hasta $10,000 MXN"},
            {"value": "medio", "label": "De $10,000 a $30,000 MXN"},
            {"value": "alto", "label": "Mas de $30,000 MXN"},
        ],
    },
]

INGRESO_MAP = {
    "hasta_25k": 25_000 * 12,
    "25k_50k": 50_000 * 12,
    "50k_100k": 100_000 * 12,
    "100k_300k": 300_000 * 12,
    "mas_300k": 500_000 * 12,
}


def get_wizard_step(step_number: int, tipo_persona: str = "fisica") -> dict | None:
    """Obtiene la definicion de un paso del wizard."""
    steps = WIZARD_STEPS_PF
    for step in steps:
        if step["step_number"] == step_number:
            return step
    return None


def generate_recommendation(answers: dict, tipo_persona: str = "fisica") -> dict:
    """
    Genera recomendacion de sociedad y regimen fiscal basada en respuestas.

    Args:
        answers: Dict con las respuestas acumuladas del wizard.
        tipo_persona: "fisica" o "moral".

    Returns:
        Dict con sociedades recomendadas, regimenes y checklist.
    """
    giro = answers.get("giro", "otro")
    ingreso_est = answers.get("ingreso_estimado", "50k_100k")
    num_socios = answers.get("num_socios", "1")
    busca_inversion = answers.get("busca_inversion", "no")
    tiene_empleados = answers.get("tiene_empleados", "no")
    importancia_deducciones = answers.get("importancia_deducciones", "baja")
    urgencia = answers.get("urgencia", "semanas")
    presupuesto = answers.get("presupuesto_constitucion", "bajo")

    ingreso_anual = INGRESO_MAP.get(ingreso_est, 600_000)

    # Puntuar sociedades
    society_scores = {}
    for key, soc in SOCIEDADES_MERCANTILES.items():
        score = 50  # Base

        # Socios
        if num_socios == "1":
            if key == "SAS":
                score += 30
            elif soc["socios_minimos"] > 1:
                score -= 20
        elif num_socios == "mas_20" and key == "SRL":
            score -= 30  # Max 50 socios

        # Inversion
        if busca_inversion == "si":
            if key == "SAPI":
                score += 30
            elif key == "SA":
                score += 15
            elif key == "SAS":
                score -= 10

        # Presupuesto
        if presupuesto in ("gratis", "bajo"):
            if key == "SAS":
                score += 25
            elif key in ("SA", "SAPI"):
                score -= 15

        # Urgencia
        if urgencia == "inmediato":
            if key == "SAS":
                score += 20

        # Tope de ingresos SAS
        tope = soc.get("tope_ingresos")
        if tope and ingreso_anual > tope:
            score -= 40

        society_scores[key] = max(score, 0)

    # Ordenar por score
    sorted_societies = sorted(
        society_scores.items(), key=lambda x: x[1], reverse=True
    )

    sociedades_recomendadas = []
    for key, score in sorted_societies[:3]:
        soc = SOCIEDADES_MERCANTILES[key]
        sociedades_recomendadas.append({
            "tipo_sociedad": key,
            "nombre_completo": soc["nombre_completo"],
            "capital_minimo": soc["capital_minimo"],
            "ventajas": soc["ventajas"],
            "desventajas": soc["desventajas"],
            "score_match": min(score, 100),
        })

    # Recomendar regimen fiscal
    regimenes_recomendados = []

    # RESICO si aplica
    if ingreso_anual <= 3_500_000 and importancia_deducciones == "baja":
        regimen_info = REGIMENES_PERSONA_FISICA["626"]
        regimenes_recomendados.append({
            "regimen": regimen_info["nombre"],
            "clave_sat": "626",
            "isr_estimado_mensual": round(ingreso_anual / 12 * 0.015, 2),
            "obligaciones": regimen_info["obligaciones"],
            "score_match": 90,
        })

    # Actividades Empresariales
    regimen_info = REGIMENES_PERSONA_FISICA["612"]
    regimenes_recomendados.append({
        "regimen": regimen_info["nombre"],
        "clave_sat": "612",
        "isr_estimado_mensual": round(ingreso_anual / 12 * 0.20, 2),
        "obligaciones": regimen_info["obligaciones"],
        "score_match": 70 if importancia_deducciones == "alta" else 50,
    })

    # Checklist de tramites
    checklist = [
        {
            "paso": 1,
            "tramite": "Obtener RFC",
            "descripcion": "Inscribirte en el Registro Federal de Contribuyentes",
            "donde": "SAT Portal (preinscripcion) + Cita presencial",
            "url": "https://www.sat.gob.mx/consulta/09789/lo-que-debes-saber-como-emprendedor-",
            "tiempo_estimado": "1-3 dias habiles",
            "costo_estimado": "Gratuito",
            "documentos_necesarios": ["CURP", "INE vigente", "Comprobante de domicilio"],
        },
        {
            "paso": 2,
            "tramite": "Obtener e.firma (firma electronica)",
            "descripcion": "Tramitar tu firma electronica avanzada ante el SAT",
            "donde": "Oficina del SAT (cita presencial obligatoria)",
            "tiempo_estimado": "1-2 dias habiles",
            "costo_estimado": "Gratuito",
            "documentos_necesarios": ["INE", "CURP", "Comprobante de domicilio", "USB"],
        },
        {
            "paso": 3,
            "tramite": "Activar Buzon Tributario",
            "descripcion": "Habilitar tu buzon para recibir notificaciones del SAT",
            "donde": "Portal SAT en linea",
            "tiempo_estimado": "10 minutos",
            "costo_estimado": "Gratuito",
            "documentos_necesarios": ["e.firma vigente"],
        },
        {
            "paso": 4,
            "tramite": "Seleccionar regimen fiscal",
            "descripcion": "Elegir el regimen en el que tributaras",
            "donde": "Portal SAT o en la oficina del SAT",
            "tiempo_estimado": "10 minutos",
            "costo_estimado": "Gratuito",
            "documentos_necesarios": ["RFC", "e.firma"],
        },
    ]

    # Si es persona moral, agregar constitucion
    if tipo_persona == "moral" or num_socios != "1":
        best_society = sorted_societies[0][0]
        if best_society == "SAS":
            checklist.insert(0, {
                "paso": 0,
                "tramite": "Constituir SAS",
                "descripcion": "Constituir Sociedad por Acciones Simplificada en linea",
                "donde": "Portal de la Secretaria de Economia (tuempresa.gob.mx)",
                "tiempo_estimado": "1-2 dias",
                "costo_estimado": "Gratuito",
                "documentos_necesarios": ["e.firma de cada socio", "CURP"],
            })
        else:
            checklist.insert(0, {
                "paso": 0,
                "tramite": f"Constituir {best_society} ante notario",
                "descripcion": f"Constituir {SOCIEDADES_MERCANTILES[best_society]['nombre_completo']}",
                "donde": "Notaria publica",
                "tiempo_estimado": "2-4 semanas",
                "costo_estimado": "$15,000 - $30,000 MXN",
                "documentos_necesarios": [
                    "INE de todos los socios",
                    "CURP de todos los socios",
                    "Comprobante de domicilio del socio administrador",
                    "Denominacion social autorizada por SE",
                ],
            })
        # Re-numerar pasos
        for i, step in enumerate(checklist):
            step["paso"] = i + 1

    # Agregar paso de IMSS si tiene empleados
    if tiene_empleados != "no":
        checklist.append({
            "paso": len(checklist) + 1,
            "tramite": "Alta patronal IMSS",
            "descripcion": "Registrarte como patron ante el IMSS",
            "donde": "Subdelegacion del IMSS",
            "tiempo_estimado": "1-3 dias habiles",
            "costo_estimado": "Gratuito",
            "documentos_necesarios": [
                "RFC", "e.firma", "Comprobante de domicilio",
                "Acta constitutiva (si es PM)", "INE del representante legal",
            ],
        })

    # ISR estimado mensual
    if regimenes_recomendados:
        carga_estimada = regimenes_recomendados[0]["isr_estimado_mensual"]
    else:
        carga_estimada = ingreso_anual / 12 * 0.20

    return {
        "sociedades_recomendadas": sociedades_recomendadas,
        "regimenes_recomendados": sorted(
            regimenes_recomendados, key=lambda x: x["score_match"], reverse=True
        ),
        "checklist_tramites": checklist,
        "carga_fiscal_estimada_mensual": round(carga_estimada, 2),
        "notas_importantes": [
            "Esta recomendacion es orientativa. Consulte a un contador certificado.",
            "Los costos de constitucion pueden variar segun la notaria y la ciudad.",
            "Las estimaciones de ISR son aproximadas y pueden variar segun deducciones reales.",
        ],
    }
