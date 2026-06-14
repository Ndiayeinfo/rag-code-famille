#!/usr/bin/env python
"""Test de recherche sémantique sur le Code de la Famille."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.indexation import IndexationService  # noqa: E402
from src.recherche import RechercheService  # noqa: E402
from src.vectorisation import VectorisationService  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Rechercher des articles dans ChromaDB")
    parser.add_argument(
        "question",
        nargs="?",
        default="Quelles sont les conditions d'âge pour se marier au Sénégal ?",
        help="Question en langage naturel",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=4,
        help="Nombre de résultats à retourner",
    )
    args = parser.parse_args()

    try:
        indexation = IndexationService()
        if indexation.count() == 0:
            print("Base vide. Lancez d'abord : scripts\\ingest.py", file=sys.stderr)
            sys.exit(1)
    except Exception:
        print("Index introuvable. Lancez d'abord : scripts\\ingest.py", file=sys.stderr)
        sys.exit(1)

    print(f"Question : {args.question}\n")
    vectorisation = VectorisationService()
    recherche = RechercheService(vectorisation, indexation)
    resultats = recherche.rechercher(args.question, top_k=args.top_k)

    for i, hit in enumerate(resultats, start=1):
        print(f"{i}. Art. {hit['id_article']} — {hit['titre']} (page {hit['page']})")
        print(f"   Score : {hit['score']}")
        print(f"   {hit['texte'][:250]}{'...' if len(hit['texte']) > 250 else ''}")
        print()


if __name__ == "__main__":
    main()
