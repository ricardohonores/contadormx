"""
Servicio RAG con ChromaDB para la base de conocimiento fiscal.

Indexa y busca documentos legales usando embeddings multilingues.
"""

import logging
from typing import Optional

import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer

from config import settings

logger = logging.getLogger(__name__)


class RAGService:
    """Servicio de Retrieval-Augmented Generation con ChromaDB."""

    def __init__(self):
        self._model: Optional[SentenceTransformer] = None
        self._client: Optional[chromadb.ClientAPI] = None

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            logger.info(f"Cargando modelo de embeddings: {settings.EMBEDDING_MODEL}")
            self._model = SentenceTransformer(settings.EMBEDDING_MODEL)
        return self._model

    @property
    def client(self) -> chromadb.ClientAPI:
        if self._client is None:
            self._client = chromadb.PersistentClient(
                path=settings.CHROMA_DB_PATH,
                settings=ChromaSettings(
                    anonymized_telemetry=False,
                    allow_reset=True,
                ),
            )
        return self._client

    def get_or_create_collection(self, name: str) -> chromadb.Collection:
        """Obtiene o crea una coleccion en ChromaDB."""
        return self.client.get_or_create_collection(
            name=name,
            metadata={"hnsw:space": "cosine"},
        )

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Genera embeddings para una lista de textos."""
        embeddings = self.model.encode(texts, normalize_embeddings=True)
        return embeddings.tolist()

    def add_documents(
        self,
        collection_name: str,
        documents: list[str],
        metadatas: list[dict],
        ids: list[str],
    ) -> int:
        """
        Agrega documentos a una coleccion con embeddings.

        Returns:
            Numero de documentos agregados.
        """
        collection = self.get_or_create_collection(collection_name)
        embeddings = self.embed_texts(documents)

        collection.upsert(
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids,
        )

        return len(documents)

    def search(
        self,
        query: str,
        collection_names: list[str] | None = None,
        n_results: int = 0,
        where: dict | None = None,
    ) -> list[dict]:
        """
        Busca documentos relevantes en una o varias colecciones.

        Args:
            query: Pregunta del usuario.
            collection_names: Lista de colecciones a buscar.
                Si es None, busca en todas.
            n_results: Numero de resultados por coleccion.
            where: Filtro de metadatos.

        Returns:
            Lista de documentos relevantes con metadata y distancia.
        """
        n_results = n_results or settings.RAG_TOP_K

        if collection_names is None:
            collection_names = self._get_all_collection_names()

        query_embedding = self.embed_texts([query])[0]
        all_results = []

        for coll_name in collection_names:
            try:
                collection = self.client.get_collection(coll_name)
                if collection.count() == 0:
                    continue

                query_params = {
                    "query_embeddings": [query_embedding],
                    "n_results": min(n_results, collection.count()),
                    "include": ["documents", "metadatas", "distances"],
                }
                if where:
                    query_params["where"] = where

                results = collection.query(**query_params)

                for i in range(len(results["documents"][0])):
                    all_results.append({
                        "collection": coll_name,
                        "document": results["documents"][0][i],
                        "metadata": results["metadatas"][0][i],
                        "distance": results["distances"][0][i],
                    })
            except Exception as e:
                logger.warning(f"Error buscando en {coll_name}: {e}")
                continue

        # Ordenar por distancia (menor = mas relevante) y tomar top-k
        all_results.sort(key=lambda x: x["distance"])
        return all_results[:n_results]

    def _get_all_collection_names(self) -> list[str]:
        """Obtiene los nombres de todas las colecciones existentes."""
        collections = self.client.list_collections()
        return [c.name for c in collections]

    def get_collection_stats(self) -> dict:
        """Retorna estadisticas de todas las colecciones."""
        stats = {}
        for coll in self.client.list_collections():
            stats[coll.name] = {
                "count": coll.count(),
                "metadata": coll.metadata,
            }
        return stats


# Singleton
rag_service = RAGService()
