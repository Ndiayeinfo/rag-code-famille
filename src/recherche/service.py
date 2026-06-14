"""Service 5 — Recherche sémantique dans la base vectorielle."""

from __future__ import annotations

from src.config import COLLECTION_NAME, TOP_K_DEFAULT
from src.indexation import IndexationService
from src.vectorisation import VectorisationService


class RechercheService:
    """Retrouve les articles les plus pertinents pour une question donnée."""

    def __init__(
        self,
        vectorisation_svc: VectorisationService,
        indexation_svc: IndexationService,
    ):
        self.vect = vectorisation_svc
        self.idx = indexation_svc
        if self.idx.collection is None:
            self.idx.collection = self.idx.client.get_collection(self.idx.collection_name)

    def rechercher(self, question: str, top_k: int = TOP_K_DEFAULT) -> list[dict]:
        vecteur_question = self.vect.encoder_question(question)
        resultats = self.idx.collection.query(
            query_embeddings=[vecteur_question],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )

        hits = []
        for doc, meta, distance in zip(
            resultats["documents"][0],
            resultats["metadatas"][0],
            resultats["distances"][0],
        ):
            score = round(1 - distance, 4)
            hits.append(
                {
                    "score": score,
                    "id_article": meta["id_article"],
                    "titre": meta["titre_article"],
                    "texte": doc,
                    "page": meta["page"],
                    "livre": meta["livre"],
                    "chapitre": meta["chapitre"],
                }
            )
        return hits
