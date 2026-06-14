"""API FastAPI — 6 services REST du pipeline RAG."""

from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.api.schemas import (
    ChatRequest,
    ChatResponse,
    ExtractResponse,
    IndexRequest,
    IndexResponse,
    SearchRequest,
    SearchResponse,
    SegmentRequest,
    SegmentResponse,
    VectorizeRequest,
    VectorizeResponse,
)
from src.config import ARTICLES_JSON, CHUNKS_JSON, PDF_PATH, ROOT
from src.extraction import ExtractionService
from src.indexation import IndexationService
from src.rag import get_recherche, get_reponse
from src.segmentation import SegmentationService
from src.vectorisation import VectorisationService

app = FastAPI(
    title="RAG Code de la Famille",
    description="Chatbot juridique expert en Code de la Famille sénégalais — 6 services REST",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if PDF_PATH.exists():
    app.mount("/documents", StaticFiles(directory=str(ROOT)), name="documents")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "services": 6}


# --- Service 1 : Extraction ---

@app.post("/api/extract", response_model=ExtractResponse)
async def extract(pdf: UploadFile | None = File(default=None)) -> ExtractResponse:
    """Upload PDF → articles extraits en JSON."""
    try:
        if pdf and pdf.filename:
            suffix = Path(pdf.filename).suffix or ".pdf"
            with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
                shutil.copyfileobj(pdf.file, tmp)
                tmp_path = Path(tmp.name)
            service = ExtractionService(tmp_path)
            articles = service.extract()
            tmp_path.unlink(missing_ok=True)
            source = pdf.filename
        else:
            if not PDF_PATH.exists():
                raise HTTPException(
                    status_code=404,
                    detail="PDF source introuvable. Uploadez un fichier ou placez CODE-DE-LA-FAMILLE.pdf à la racine.",
                )
            service = ExtractionService(PDF_PATH)
            articles = service.extract()
            source = PDF_PATH.name

        ARTICLES_JSON.parent.mkdir(parents=True, exist_ok=True)
        payload = {"source": source, "total_articles": len(articles), "articles": articles}
        ARTICLES_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

        return ExtractResponse(**payload)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Extraction échouée : {exc}") from exc


# --- Service 2 : Segmentation ---

@app.post("/api/segment", response_model=SegmentResponse)
def segment(body: SegmentRequest | None = None) -> SegmentResponse:
    """Articles JSON → chunks avec métadonnées."""
    try:
        segmentation = SegmentationService()
        if body and body.articles:
            articles = [a.model_dump() for a in body.articles]
            source = "request_body"
        elif ARTICLES_JSON.exists():
            articles = json.loads(ARTICLES_JSON.read_text(encoding="utf-8"))["articles"]
            source = ARTICLES_JSON.name
        else:
            raise HTTPException(
                status_code=404,
                detail="Aucun article disponible. Lancez d'abord POST /api/extract.",
            )

        chunks = segmentation.segment(articles)
        payload = {"source": source, "total_chunks": len(chunks), "chunks": chunks}
        CHUNKS_JSON.parent.mkdir(parents=True, exist_ok=True)
        CHUNKS_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return SegmentResponse(**payload)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Segmentation échouée : {exc}") from exc


# --- Service 3 : Vectorisation ---

@app.post("/api/vectorize", response_model=VectorizeResponse)
def vectorize(body: VectorizeRequest | None = None) -> VectorizeResponse:
    """Chunks → embeddings."""
    try:
        if body and body.chunks:
            chunks = body.chunks
        elif CHUNKS_JSON.exists():
            chunks = json.loads(CHUNKS_JSON.read_text(encoding="utf-8"))["chunks"]
        else:
            raise HTTPException(
                status_code=404,
                detail="Aucun chunk disponible. Lancez d'abord POST /api/segment.",
            )

        vectorisation = VectorisationService()
        vectorises = vectorisation.vectoriser(chunks)
        return VectorizeResponse(
            total=len(vectorises),
            dimension=vectorisation.dimension,
            model=vectorisation.model_name,
            chunks=vectorises,
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Vectorisation échouée : {exc}") from exc


# --- Service 4 : Indexation ---

@app.post("/api/index", response_model=IndexResponse)
def index(body: IndexRequest | None = None) -> IndexResponse:
    """Chunks vectorisés → stockage ChromaDB."""
    try:
        reset = body.reset if body else False

        if body and body.chunks:
            chunks = body.chunks
        elif CHUNKS_JSON.exists():
            chunks = json.loads(CHUNKS_JSON.read_text(encoding="utf-8"))["chunks"]
        else:
            raise HTTPException(
                status_code=404,
                detail="Aucun chunk disponible. Lancez d'abord POST /api/segment.",
            )

        vectorisation = VectorisationService()

        if not chunks or "embedding" not in chunks[0]:
            chunks = vectorisation.vectoriser(chunks)

        indexation = IndexationService()
        indexation.creer_collection(vectorisation.dimension, reset=reset)
        total = indexation.indexer(chunks)

        return IndexResponse(
            collection=indexation.collection_name,
            total_indexed=total,
            dimension=vectorisation.dimension,
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Indexation échouée : {exc}") from exc


# --- Service 5 : Recherche ---

@app.post("/api/search", response_model=SearchResponse)
def search(body: SearchRequest) -> SearchResponse:
    """Question → top-K articles avec scores et pages."""
    try:
        resultats = get_recherche().rechercher(body.question, top_k=body.top_k)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Index indisponible : {exc}") from exc

    return SearchResponse(question=body.question, resultats=resultats)


# --- Service 6 : Réponse LLM ---

@app.post("/api/chat", response_model=ChatResponse)
def chat(body: ChatRequest) -> ChatResponse:
    """Question → réponse générée + sources cliquables."""
    try:
        articles = get_recherche().rechercher(body.question, top_k=body.top_k)
        resultat = get_reponse().generer(body.question, articles)
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Service indisponible : {exc}") from exc

    return ChatResponse(**resultat)
