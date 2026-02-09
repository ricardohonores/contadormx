"""
Servicio de indexacion de documentos legales en ChromaDB.

Lee archivos Markdown de knowledge_base/ y los indexa con chunking
estrategico por tipo de documento.
"""

import hashlib
import logging
import os
import re

from config import settings
from services.rag_service import rag_service

logger = logging.getLogger(__name__)

# Configuracion de chunking por tipo de documento
CHUNKING_CONFIG = {
    "leyes": {
        "chunk_size": 800,
        "chunk_overlap": 150,
        "separators": ["\n## ", "\n### ", "\nArticulo ", "\n\n", "\n"],
        "collection_map": {
            "ley_isr": "fiscal_isr",
            "ley_iva": "fiscal_iva",
            "codigo_fiscal": "fiscal_cff",
            "ley_ieps": "fiscal_ieps",
            "ley_seguro": "fiscal_imss",
        },
    },
    "miscelanea_fiscal": {
        "chunk_size": 600,
        "chunk_overlap": 100,
        "separators": ["\n## ", "\nRegla ", "\n\n", "\n"],
        "collection_map": {"default": "fiscal_miscelanea"},
    },
    "guias_sat": {
        "chunk_size": 500,
        "chunk_overlap": 80,
        "separators": ["\n## ", "\n### ", "\n\n", "\n"],
        "collection_map": {"default": "sat_guides"},
    },
    "reforma_fiscal_2026": {
        "chunk_size": 600,
        "chunk_overlap": 100,
        "separators": ["\n## ", "\n### ", "\n\n", "\n"],
        "collection_map": {"default": "reforma_2026"},
    },
    "sociedades_mercantiles": {
        "chunk_size": 500,
        "chunk_overlap": 80,
        "separators": ["\n## ", "\n### ", "\n\n", "\n"],
        "collection_map": {"default": "sociedades"},
    },
}


def _simple_chunk(text: str, chunk_size: int, overlap: int, separators: list[str]) -> list[str]:
    """Divide texto en chunks respetando separadores."""
    chunks = []
    current = ""

    # Dividir por el separador mas grande que encuentre
    parts = [text]
    for sep in separators:
        new_parts = []
        for part in parts:
            if len(part) <= chunk_size:
                new_parts.append(part)
            else:
                split = part.split(sep)
                new_parts.extend(
                    [sep + s if i > 0 else s for i, s in enumerate(split) if s.strip()]
                )
        parts = new_parts

    # Recombinar partes en chunks del tamano correcto
    for part in parts:
        if len(current) + len(part) <= chunk_size:
            current += part
        else:
            if current.strip():
                chunks.append(current.strip())
            # Overlap: tomar los ultimos N caracteres
            if overlap > 0 and current:
                current = current[-overlap:] + part
            else:
                current = part

    if current.strip():
        chunks.append(current.strip())

    return [c for c in chunks if len(c) > 50]  # Ignorar chunks muy pequenos


def _extract_metadata(text: str, filename: str, folder: str) -> dict:
    """Extrae metadatos del contenido y nombre del archivo."""
    metadata = {
        "source_file": filename,
        "folder": folder,
        "year": 2026,
    }

    # Intentar extraer articulo de ley
    art_match = re.search(r"Art[ií]culo\s+(\d+[\-\w]*)", text)
    if art_match:
        metadata["articulo"] = f"Art. {art_match.group(1)}"

    # Intentar extraer titulo (primer heading)
    title_match = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
    if title_match:
        metadata["titulo"] = title_match.group(1)[:100]

    return metadata


def index_knowledge_base(base_path: str | None = None) -> dict:
    """
    Indexa todos los documentos de la knowledge_base en ChromaDB.

    Returns:
        Dict con estadisticas de indexacion.
    """
    base_path = base_path or settings.KNOWLEDGE_BASE_PATH
    stats = {"total_files": 0, "total_chunks": 0, "collections": {}}

    for folder_name, config in CHUNKING_CONFIG.items():
        folder_path = os.path.join(base_path, folder_name)
        if not os.path.exists(folder_path):
            logger.warning(f"Carpeta no encontrada: {folder_path}")
            continue

        for filename in os.listdir(folder_path):
            if not filename.endswith(".md"):
                continue

            filepath = os.path.join(folder_path, filename)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()

            if not content.strip():
                continue

            stats["total_files"] += 1

            # Determinar coleccion
            basename = filename.replace(".md", "")
            collection_name = config["collection_map"].get(
                basename,
                config["collection_map"].get("default", f"fiscal_{basename}"),
            )

            # Para leyes, mapear por nombre de archivo
            for key, coll in config["collection_map"].items():
                if key in basename:
                    collection_name = coll
                    break

            # Chunking
            chunks = _simple_chunk(
                content,
                config["chunk_size"],
                config["chunk_overlap"],
                config["separators"],
            )

            # Preparar datos para ChromaDB
            documents = []
            metadatas = []
            ids = []

            for i, chunk in enumerate(chunks):
                doc_id = hashlib.md5(
                    f"{collection_name}:{filename}:{i}".encode()
                ).hexdigest()

                metadata = _extract_metadata(chunk, filename, folder_name)
                metadata["chunk_index"] = i

                documents.append(chunk)
                metadatas.append(metadata)
                ids.append(doc_id)

            # Indexar en ChromaDB
            if documents:
                count = rag_service.add_documents(
                    collection_name=collection_name,
                    documents=documents,
                    metadatas=metadatas,
                    ids=ids,
                )
                stats["total_chunks"] += count
                stats["collections"][collection_name] = (
                    stats["collections"].get(collection_name, 0) + count
                )
                logger.info(
                    f"Indexados {count} chunks de {filename} en {collection_name}"
                )

    return stats
