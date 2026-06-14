"""Service 3 — Vectorisation des chunks (embeddings)."""

from __future__ import annotations

from sentence_transformers import SentenceTransformer

from src.config import EMBEDDING_MODEL, HF_TOKEN


class VectorisationService:
    """Transforme les chunks textuels en vecteurs denses."""

    def __init__(self, model_name: str = EMBEDDING_MODEL):
        self.model_name = model_name
        self.model = SentenceTransformer(model_name, token=HF_TOKEN)

    @property
    def dimension(self) -> int:
        return self.model.get_embedding_dimension()

    def vectoriser(self, chunks: list[dict], batch_size: int = 32) -> list[dict]:
        textes = [f"passage: {chunk['texte']}" for chunk in chunks]
        embeddings = self.model.encode(
            textes,
            batch_size=batch_size,
            show_progress_bar=True,
            normalize_embeddings=True,
        )

        vectorised = []
        for chunk, vec in zip(chunks, embeddings):
            enriched = dict(chunk)
            enriched["embedding"] = vec.tolist()
            vectorised.append(enriched)
        return vectorised

    def encoder_question(self, question: str) -> list[float]:
        vecteur = self.model.encode(
            [f"query: {question}"],
            normalize_embeddings=True,
        )[0]
        return vecteur.tolist()
