#!/bin/bash
set -e

echo "=== RAG Code de la Famille — demarrage ==="

if [ ! -f "data/processed/articles.json" ]; then
  echo "-> Extraction du PDF (premiere execution)..."
  python scripts/extract.py
fi

CHROMA_READY=false
if [ "${FORCE_REINGEST:-0}" != "1" ]; then
  if python -c "
from src.indexation import IndexationService
try:
    idx = IndexationService()
    col = idx.client.get_collection(idx.collection_name)
    exit(0 if col.count() > 0 else 1)
except Exception:
    exit(1)
" 2>/dev/null; then
    CHROMA_READY=true
  fi
fi

if [ "$CHROMA_READY" = false ]; then
  echo "-> Ingestion vectorielle (modele: ${EMBEDDING_MODEL:-intfloat/multilingual-e5-large})..."
  python scripts/ingest.py --reset
else
  echo "-> Index ChromaDB existant detecte, ingestion ignoree."
  echo "  (FORCE_REINGEST=1 pour forcer une re-indexation)"
fi

echo "-> Demarrage de l'API..."
exec uvicorn src.api.main:app --host 0.0.0.0 --port 8000
