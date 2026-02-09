#!/usr/bin/env python3
"""
Script para indexar documentos de knowledge_base en ChromaDB.

Uso:
    python scripts/index_documents.py
    python scripts/index_documents.py --path /ruta/al/knowledge_base
"""

import argparse
import sys
import os

# Agregar backend al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from services.document_indexer import index_knowledge_base
from services.rag_service import rag_service


def main():
    parser = argparse.ArgumentParser(description="Indexar documentos fiscales en ChromaDB")
    parser.add_argument("--path", default=None, help="Ruta a knowledge_base/")
    args = parser.parse_args()

    print("=" * 60)
    print("ContadorMX - Indexacion de Knowledge Base")
    print("=" * 60)

    stats = index_knowledge_base(args.path)

    print(f"\nArchivos procesados: {stats['total_files']}")
    print(f"Total chunks indexados: {stats['total_chunks']}")
    print("\nChunks por coleccion:")
    for coll, count in sorted(stats["collections"].items()):
        print(f"  {coll}: {count}")

    print("\nEstadisticas de colecciones ChromaDB:")
    for name, info in rag_service.get_collection_stats().items():
        print(f"  {name}: {info['count']} documentos")

    print("\nIndexacion completada.")


if __name__ == "__main__":
    main()
