"""Orchestration des services RAG (singleton lazy-loaded)."""

from __future__ import annotations

from src.indexation import IndexationService
from src.recherche import RechercheService
from src.reponse import ReponseService
from src.vectorisation import VectorisationService

_vectorisation: VectorisationService | None = None
_indexation: IndexationService | None = None
_recherche: RechercheService | None = None
_reponse: ReponseService | None = None


def get_vectorisation() -> VectorisationService:
    global _vectorisation
    if _vectorisation is None:
        _vectorisation = VectorisationService()
    return _vectorisation


def get_indexation() -> IndexationService:
    global _indexation
    if _indexation is None:
        _indexation = IndexationService()
    _indexation.collection = _indexation.client.get_collection(
        _indexation.collection_name
    )
    return _indexation


def get_recherche() -> RechercheService:
    global _recherche
    idx = get_indexation()
    if _recherche is None:
        _recherche = RechercheService(get_vectorisation(), idx)
    else:
        _recherche.idx = idx
    return _recherche


def get_reponse() -> ReponseService:
    global _reponse
    if _reponse is None:
        _reponse = ReponseService()
    return _reponse
