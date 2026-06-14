#!/usr/bin/env python
"""Pipeline d'ingestion : segmentation → vectorisation → indexation ChromaDB."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import ARTICLES_JSON, CHUNKS_JSON  # noqa: E402
from src.extraction import ExtractionService  # noqa: E402
from src.indexation import IndexationService  # noqa: E402
from src.segmentation import SegmentationService  # noqa: E402
from src.vectorisation import VectorisationService  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingérer le Code de la Famille dans ChromaDB")
    parser.add_argument(
        "--articles",
        type=Path,
        default=ARTICLES_JSON,
        help="Fichier JSON des articles extraits",
    )
    parser.add_argument(
        "--pdf",
        type=Path,
        default=ROOT / "CODE-DE-LA-FAMILLE.pdf",
        help="PDF source (utilisé si articles.json absent)",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Réinitialiser la collection ChromaDB avant indexation",
    )
    args = parser.parse_args()

    if not args.articles.exists():
        if not args.pdf.exists():
            print("Erreur : ni articles.json ni le PDF source n'existent.", file=sys.stderr)
            sys.exit(1)
        print("articles.json absent — lancement de l'extraction...")
        ExtractionService(args.pdf).extract_to_json(args.articles)

    print("1/4 Segmentation...")
    segmentation = SegmentationService()
    chunks_path = segmentation.segment_to_json(args.articles, CHUNKS_JSON)
    chunks = segmentation.segment_from_file(args.articles)
    print(f"   ✓ {len(chunks)} chunks → {chunks_path}")

    print("2/4 Chargement du modèle d'embedding...")
    vectorisation = VectorisationService()
    print(f"   ✓ {vectorisation.model_name} (dim={vectorisation.dimension})")

    print("3/4 Vectorisation...")
    chunks_vectorises = vectorisation.vectoriser(chunks)
    print(f"   ✓ {len(chunks_vectorises)} vecteurs générés")

    print("4/4 Indexation ChromaDB...")
    indexation = IndexationService()
    indexation.creer_collection(vectorisation.dimension, reset=args.reset)
    total = indexation.indexer(chunks_vectorises)
    print(f"   ✓ {total} chunks indexés (collection : {indexation.collection_name})")

    print("\nIngestion terminée. Testez avec :")
    print(r"   .\.venv\Scripts\python.exe scripts\search.py")


if __name__ == "__main__":
    main()
