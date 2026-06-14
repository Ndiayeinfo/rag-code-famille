#!/usr/bin/env python
"""Vérifie la conformité aux exigences du cahier des charges ISI."""

from __future__ import annotations

import json
import sys
import urllib.request

API = "http://127.0.0.1:8000"

REQUIRED_ENDPOINTS = [
    ("POST", "/api/extract"),
    ("POST", "/api/segment"),
    ("POST", "/api/vectorize"),
    ("POST", "/api/index"),
    ("POST", "/api/search"),
    ("POST", "/api/chat"),
]

REQUIRED_FILES = [
    "src/extraction/service.py",
    "src/segmentation/service.py",
    "src/vectorisation/service.py",
    "src/indexation/service.py",
    "src/recherche/service.py",
    "src/reponse/service.py",
    "src/api/main.py",
    "frontend/src/components/PdfViewer.jsx",
    "docker-compose.yml",
    "Dockerfile",
    "CODE-DE-LA-FAMILLE.pdf",
    "data/processed/articles.json",
]


def check_openapi() -> tuple[list[str], list[str]]:
    ok, fail = [], []
    with urllib.request.urlopen(f"{API}/openapi.json", timeout=10) as resp:
        spec = json.loads(resp.read().decode())
    paths = spec.get("paths", {})
    for method, path in REQUIRED_ENDPOINTS:
        route = paths.get(path, {})
        if method.lower() in route:
            ok.append(f"{method} {path}")
        else:
            fail.append(f"{method} {path} — absent de l'API")
    return ok, fail


def check_files(root) -> tuple[list[str], list[str]]:
    ok, fail = [], []
    for rel in REQUIRED_FILES:
        p = root / rel
        if p.exists():
            ok.append(rel)
        else:
            fail.append(f"{rel} — manquant")
    return ok, fail


def main() -> int:
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    print("Audit de conformité — Projet RAG Code de la Famille\n")

    ok_files, fail_files = check_files(root)
    print(f"Fichiers requis : {len(ok_files)}/{len(REQUIRED_FILES)} OK")
    for f in fail_files:
        print(f"  ✗ {f}")

    try:
        with urllib.request.urlopen(f"{API}/health", timeout=5) as resp:
            health = json.loads(resp.read().decode())
        print(f"\nAPI backend : OK ({health})")
        ok_eps, fail_eps = check_openapi()
        print(f"Endpoints REST : {len(ok_eps)}/6")
        for ep in ok_eps:
            print(f"  ✓ {ep}")
        for ep in fail_eps:
            print(f"  ✗ {ep}")
    except Exception as exc:
        print(f"\nAPI backend : inaccessible ({exc})")
        print("  → Démarrez : uvicorn src.api.main:app --reload --port 8000")
        fail_eps = REQUIRED_ENDPOINTS.copy()
        ok_eps = []

    total_fail = len(fail_files) + len(fail_eps)
    print(f"\n{'=' * 50}")
    if total_fail:
        print(f"Écarts restants : {total_fail}")
        return 1
    print("✓ Conformité complète aux exigences du cahier des charges")
    return 0


if __name__ == "__main__":
    sys.exit(main())
