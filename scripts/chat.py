#!/usr/bin/env python
"""Test du chatbot RAG en ligne de commande."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.rag import get_recherche, get_reponse  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Chatbot juridique — Code de la Famille")
    parser.add_argument(
        "question",
        nargs="?",
        default="Quelles sont les conditions d'âge pour se marier au Sénégal ?",
    )
    parser.add_argument("--top-k", type=int, default=4)
    args = parser.parse_args()

    print(f"Question : {args.question}\n")
    print("Recherche des articles pertinents...")

    try:
        articles = get_recherche().rechercher(args.question, top_k=args.top_k)
        resultat = get_reponse().generer(args.question, articles)
    except Exception as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        sys.exit(1)

    print(f"\nModèle : {resultat['modele']}")

    print("\n" + "=" * 60)
    print("RÉPONSE")
    print("=" * 60)
    print(resultat["reponse"])

    if resultat["sources"]:
        print("\n" + "-" * 60)
        print("SOURCES (liens PDF)")
        print("-" * 60)
        for src in resultat["sources"]:
            print(
                f"  Art. {src['id_article']} — {src['titre']} "
                f"(page {src['page']}) [score: {src['score']}]"
            )
            print(f"  → {src['lien_pdf']}")


if __name__ == "__main__":
    main()
