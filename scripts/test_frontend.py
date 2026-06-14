#!/usr/bin/env python
"""Tests d'intégration via le proxy frontend (comme le navigateur)."""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

FRONTEND = "http://127.0.0.1:8080"
QUESTIONS = [
    {
        "label": "Âge du mariage",
        "question": "Quelles sont les conditions d'âge pour se marier au Sénégal ?",
        "expect_article": "111",
        "expect_keywords": ["18", "16"],
    },
    {
        "label": "Causes du divorce",
        "question": "Quelles sont les causes du divorce au Sénégal ?",
        "expect_article": "166",
        "expect_keywords": ["divorce"],
    },
    {
        "label": "Adoption",
        "question": "Quelles sont les conditions de l'adoption plénière ?",
        "expect_article": None,
        "expect_keywords": ["adoption"],
    },
]


def post_chat(question: str, top_k: int = 4) -> dict:
    payload = json.dumps({"question": question, "top_k": top_k}).encode("utf-8")
    req = urllib.request.Request(
        f"{FRONTEND}/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_pdf_url(path: str) -> int:
    req = urllib.request.Request(f"{FRONTEND}{path.split('#')[0]}", method="GET")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.status


def main() -> int:
    print(f"Tests via proxy frontend → {FRONTEND}\n")
    errors: list[str] = []

    # Frontend HTML
    try:
        with urllib.request.urlopen(FRONTEND, timeout=10) as resp:
            html = resp.read().decode("utf-8", errors="replace")
            if "Code de la Famille" not in html:
                errors.append("Page HTML : titre 'Code de la Famille' absent")
            else:
                print("✓ Page frontend accessible (HTML OK)")
    except Exception as exc:
        errors.append(f"Page frontend : {exc}")
        print("\nÉCHEC — frontend inaccessible")
        return 1

    for i, test in enumerate(QUESTIONS, 1):
        print(f"\n--- Test {i}/3 : {test['label']} ---")
        print(f"Q : {test['question']}")

        try:
            data = post_chat(test["question"])
        except Exception as exc:
            errors.append(f"{test['label']} : requête échouée — {exc}")
            print(f"✗ Erreur API : {exc}")
            continue

        modele = data.get("modele", "")
        reponse = data.get("reponse", "")
        sources = data.get("sources", [])

        print(f"  Modèle   : {modele}")
        print(f"  Sources  : {len(sources)}")

        if "retrieval-only" in modele:
            errors.append(f"{test['label']} : mode retrieval-only (Claude non actif)")

        if not modele.startswith("claude:"):
            print(f"  ⚠ Modèle inattendu : {modele}")

        if not reponse.strip():
            errors.append(f"{test['label']} : réponse vide")

        if not sources:
            errors.append(f"{test['label']} : aucune source")
        else:
            top = sources[0]
            print(
                f"  Top source : Art. {top['id_article']} — {top.get('titre', '')} "
                f"(p.{top['page']}, score {top['score']})"
            )

            if test["expect_article"] and top["id_article"] != test["expect_article"]:
                ids = [s["id_article"] for s in sources]
                if test["expect_article"] not in ids:
                    errors.append(
                        f"{test['label']} : Art. {test['expect_article']} absent des sources "
                        f"(trouvé : {ids})"
                    )
                else:
                    print(f"  ✓ Art. {test['expect_article']} présent dans les sources")

            lien = top.get("lien_pdf", "")
            if not lien.startswith("/documents/") or "#page=" not in lien:
                errors.append(f"{test['label']} : lien_pdf invalide — {lien}")
            else:
                try:
                    status = check_pdf_url(lien)
                    if status == 200:
                        print(f"  ✓ PDF accessible via proxy ({lien.split('#')[0]})")
                    else:
                        errors.append(f"{test['label']} : PDF status {status}")
                except Exception as exc:
                    errors.append(f"{test['label']} : PDF inaccessible — {exc}")

        reponse_lower = reponse.lower()
        for kw in test["expect_keywords"]:
            if kw.lower() not in reponse_lower and not any(
                kw.lower() in (s.get("titre") or "").lower() for s in sources
            ):
                errors.append(f"{test['label']} : mot-clé '{kw}' absent de la réponse")

        if not errors or all(test["label"] not in e for e in errors[-3:]):
            print(f"  ✓ Réponse reçue ({len(reponse)} caractères)")

    print("\n" + "=" * 50)
    if errors:
        print(f"ÉCHECS ({len(errors)}) :")
        for err in errors:
            print(f"  ✗ {err}")
        return 1

    print("✓ Tous les tests passent — interface + API + PDF OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
