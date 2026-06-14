#!/usr/bin/env python
"""Déploiement Docker — lancement et vérification."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(cmd: list[str], cwd: Path = ROOT) -> None:
    print(f"$ {' '.join(cmd)}")
    subprocess.run(cmd, cwd=cwd, check=True)


def wait_health(url: str, timeout: int = 600) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=5) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            pass
        print("  En attente du backend (ingestion en cours)…")
        time.sleep(15)
    return False


def main() -> None:
    parser = argparse.ArgumentParser(description="Déployer le projet RAG avec Docker Compose")
    parser.add_argument("--build", action="store_true", help="Reconstruire les images")
    parser.add_argument("--force-reingest", action="store_true", help="Forcer la ré-indexation au démarrage")
    args = parser.parse_args()

    if not (ROOT / "CODE-DE-LA-FAMILLE.pdf").exists():
        print("Erreur : CODE-DE-LA-FAMILLE.pdf introuvable à la racine du projet.", file=sys.stderr)
        sys.exit(1)

    if not (ROOT / ".env").exists():
        print("Erreur : fichier .env manquant. Copiez .env.example → .env et configurez vos clés.", file=sys.stderr)
        sys.exit(1)

    cmd = ["docker", "compose", "up", "-d"]
    if args.build:
        cmd = ["docker", "compose", "up", "-d", "--build"]

    env = {}
    if args.force_reingest:
        env["FORCE_REINGEST"] = "1"

    print("=== Déploiement Docker Compose ===\n")
    subprocess.run(cmd, cwd=ROOT, check=True, env={**os.environ, **env})

    print("\n=== Vérification ===")
    if wait_health("http://127.0.0.1:8000/health"):
        print("✓ Backend prêt → http://127.0.0.1:8000/docs")
    else:
        print("⚠ Backend non disponible dans le délai imparti. Consultez : docker compose logs -f backend")
        sys.exit(1)

    try:
        with urllib.request.urlopen("http://127.0.0.1:8080", timeout=5) as resp:
            if resp.status == 200:
                print("✓ Frontend prêt → http://127.0.0.1:8080")
    except Exception:
        print("⚠ Frontend non disponible. Consultez : docker compose logs -f frontend")

    print("\nCommandes utiles :")
    print("  docker compose logs -f")
    print("  docker compose down")
    print("  FORCE_REINGEST=1 docker compose up -d --build backend")


if __name__ == "__main__":
    main()
