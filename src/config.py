"""Configuration partagée du pipeline RAG."""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

PDF_PATH = ROOT / "CODE-DE-LA-FAMILLE.pdf"
ARTICLES_JSON = ROOT / "data" / "processed" / "articles.json"
CHUNKS_JSON = ROOT / "data" / "processed" / "chunks.json"
CHROMA_PATH = ROOT / "data" / "chroma"

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "intfloat/multilingual-e5-large")
COLLECTION_NAME = "code_famille_senegal"
HF_TOKEN = os.getenv("HF_TOKEN") or None

PDF_FILENAME = PDF_PATH.name

# LLM — Claude (prioritaire) ou OpenAI
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY") or None
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY") or None
LLM_PROVIDER = (os.getenv("LLM_PROVIDER") or "").strip().lower()
LLM_MODEL = (os.getenv("LLM_MODEL") or "").strip()

MAX_CHUNK_TOKENS = 500
OVERLAP_TOKENS = 80
TOP_K_DEFAULT = 4
