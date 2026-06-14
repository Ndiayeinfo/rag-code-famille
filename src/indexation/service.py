"""Service 4 — Indexation et stockage dans ChromaDB."""

from __future__ import annotations

import chromadb

from src.config import CHROMA_PATH, COLLECTION_NAME


class IndexationService:
    """Stocke les vecteurs et métadonnées dans une base ChromaDB persistante."""

    def __init__(
        self,
        persist_path: str | None = None,
        collection_name: str = COLLECTION_NAME,
    ):
        self.persist_path = str(persist_path or CHROMA_PATH)
        self.collection_name = collection_name
        self.client = chromadb.PersistentClient(path=self.persist_path)
        self.collection = None

    def creer_collection(self, dimension: int, reset: bool = False) -> None:
        if reset:
            try:
                self.client.delete_collection(self.collection_name)
            except (ValueError, chromadb.errors.NotFoundError):
                pass

        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        self._dimension = dimension

    def indexer(self, chunks: list[dict], batch_size: int = 100) -> int:
        if self.collection is None:
            raise RuntimeError("Appelez creer_collection() avant indexer().")

        total = 0
        for start in range(0, len(chunks), batch_size):
            batch = chunks[start : start + batch_size]
            self.collection.upsert(
                ids=[chunk["chunk_id"] for chunk in batch],
                embeddings=[chunk["embedding"] for chunk in batch],
                documents=[chunk["texte"] for chunk in batch],
                metadatas=[
                    {
                        "id_article": chunk["id_article"],
                        "titre_article": chunk["titre_article"],
                        "page": chunk["page"],
                        "page_debut": chunk["page_debut"],
                        "page_fin": chunk["page_fin"],
                        "livre": chunk["livre"],
                        "chapitre": chunk["chapitre"],
                        "section": chunk.get("section", ""),
                    }
                    for chunk in batch
                ],
            )
            total += len(batch)
        return total

    def count(self) -> int:
        if self.collection is None:
            self.collection = self.client.get_collection(self.collection_name)
        return self.collection.count()
