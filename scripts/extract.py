#!/usr/bin/env python
"""Lance l'extraction du Code de la Famille (PDF → JSON)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.extraction import ExtractionService  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extraire les articles du Code de la Famille (PDF → JSON)"
    )
    parser.add_argument(
        "--pdf",
        type=Path,
        default=ROOT / "CODE-DE-LA-FAMILLE.pdf",
        help="Chemin vers le PDF source",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "data" / "processed" / "articles.json",
        help="Chemin du fichier JSON de sortie",
    )
    parser.add_argument(
        "--sample",
        type=int,
        default=0,
        help="Afficher un échantillon de N articles après extraction",
    )
    args = parser.parse_args()

    if not args.pdf.exists():
        print(f"Erreur : PDF introuvable → {args.pdf}", file=sys.stderr)
        sys.exit(1)

    print(f"Extraction de {args.pdf.name}...")
    service = ExtractionService(args.pdf)
    output = service.extract_to_json(args.output)
    articles = service.extract()

    print(f"✓ {len(articles)} articles extraits")
    print(f"✓ JSON écrit → {output}")

    if args.sample > 0:
        ids = {"1", "111", "112", "157", "214"}
        shown = 0
        for art in articles:
            if art["id_article"] in ids or shown < args.sample:
                print(f"\n--- Art. {art['id_article']} — {art['titre_article']} ---")
                print(f"Pages : {art['page_debut']}-{art['page_fin']} | {art['livre'][:50]}...")
                print(art["texte"][:300] + ("..." if len(art["texte"]) > 300 else ""))
                shown += 1
                if shown >= args.sample and ids.issubset(
                    {a["id_article"] for a in articles[: shown + 50]}
                ):
                    break


if __name__ == "__main__":
    main()
