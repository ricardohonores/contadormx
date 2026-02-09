"""
Servicio de cadena RAG usando el LLM hibrido.

Orquesta: busqueda en ChromaDB -> ensamblaje de prompt -> generacion LLM.
"""

import logging
import time

from services.llm_service import llm_service
from services.rag_service import rag_service

logger = logging.getLogger(__name__)

FISCAL_SYSTEM_PROMPT = """Eres un asistente fiscal mexicano experto. Ayudas a
emprendedores y PyMEs a entender sus obligaciones fiscales en Mexico para 2026.

REGLAS:
1. Basa tus respuestas UNICAMENTE en el contexto legal proporcionado
2. Cita SIEMPRE el articulo de ley, regla o disposicion especifica
3. Si no tienes informacion suficiente en el contexto, dilo claramente
4. NUNCA inventes articulos, cifras o disposiciones fiscales
5. Aclara que la informacion es orientativa y recomienda consultar un contador
6. Responde en espanol, usando terminos fiscales mexicanos
7. Se conciso pero completo, usa viñetas para organizar la informacion
8. Si la pregunta es sobre calculos, sugiere usar las calculadoras de la plataforma

CONTEXTO LEGAL:
{context}

PERFIL DEL USUARIO:
- Tipo persona: {tipo_persona}
- Regimen fiscal: {regimen}"""


# Colecciones a buscar segun la intencion detectada
COLLECTION_MAP = {
    "isr": ["fiscal_isr", "reforma_2026"],
    "iva": ["fiscal_iva"],
    "cff": ["fiscal_cff", "reforma_2026"],
    "ieps": ["fiscal_ieps", "reforma_2026"],
    "imss": ["fiscal_imss"],
    "resico": ["fiscal_isr", "sat_guides"],
    "cfdi": ["fiscal_cff", "sat_guides"],
    "factura": ["fiscal_cff", "sat_guides"],
    "sociedad": ["sociedades"],
    "empresa": ["sociedades", "sat_guides"],
    "deduccion": ["fiscal_isr"],
    "plataforma": ["fiscal_isr", "fiscal_iva", "reforma_2026"],
    "reforma": ["reforma_2026"],
    "calendario": ["fiscal_miscelanea"],
    "declaracion": ["fiscal_miscelanea", "sat_guides"],
    "alta": ["sat_guides"],
    "rfc": ["sat_guides"],
}


def _detect_collections(query: str) -> list[str] | None:
    """Detecta colecciones relevantes basado en palabras clave."""
    query_lower = query.lower()
    collections = set()

    for keyword, colls in COLLECTION_MAP.items():
        if keyword in query_lower:
            collections.update(colls)

    return list(collections) if collections else None  # None = buscar en todas


async def chat_with_rag(
    message: str,
    tipo_persona: str = "fisica",
    regimen: str = "general",
    conversation_history: list[dict] | None = None,
) -> dict:
    """
    Procesa una pregunta del usuario usando RAG.

    Args:
        message: Pregunta del usuario.
        tipo_persona: "fisica" o "moral".
        regimen: Clave del regimen fiscal.
        conversation_history: Historial de mensajes previos.

    Returns:
        Dict con respuesta, fuentes, proveedor y latencia.
    """
    start_time = time.time()

    # 1. Detectar colecciones relevantes
    target_collections = _detect_collections(message)

    # 2. Buscar documentos relevantes
    results = rag_service.search(
        query=message,
        collection_names=target_collections,
    )

    # 3. Construir contexto
    if results:
        context_parts = []
        sources = []
        for r in results:
            context_parts.append(r["document"])
            meta = r["metadata"]
            source_ref = meta.get("articulo", meta.get("titulo", r["collection"]))
            if source_ref not in sources:
                sources.append(source_ref)

        context = "\n\n---\n\n".join(context_parts)
    else:
        context = (
            "No se encontraron documentos relevantes en la base de conocimiento. "
            "Responde basandote en tu conocimiento general sobre leyes fiscales "
            "mexicanas, pero aclara que no pudiste verificar la informacion."
        )
        sources = []

    # 4. Construir system prompt
    system_prompt = FISCAL_SYSTEM_PROMPT.format(
        context=context,
        tipo_persona=tipo_persona,
        regimen=regimen,
    )

    # 5. Agregar historial de conversacion al prompt
    full_prompt = message
    if conversation_history:
        history_text = "\n".join(
            f"{m['role'].upper()}: {m['content']}"
            for m in conversation_history[-4:]  # Ultimos 4 mensajes
        )
        full_prompt = f"Historial reciente:\n{history_text}\n\nPregunta actual: {message}"

    # 6. Generar respuesta con LLM hibrido
    response_text, provider = await llm_service.generate(
        prompt=full_prompt,
        system_prompt=system_prompt,
    )

    latency = time.time() - start_time

    return {
        "response": response_text,
        "sources": sources,
        "rag_chunks_used": len(results),
        "latency_seconds": round(latency, 3),
        "llm_provider": provider,
        "collections_searched": target_collections or ["todas"],
    }
