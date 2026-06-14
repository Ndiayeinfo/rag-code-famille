from pydantic import BaseModel, Field


# --- Recherche & Chat ---

class SearchRequest(BaseModel):
    question: str = Field(..., min_length=3)
    top_k: int = Field(default=4, ge=1, le=10)


class SourceItem(BaseModel):
    id_article: str
    titre: str
    page: int
    score: float
    livre: str = ""
    lien_pdf: str


class SearchResultItem(BaseModel):
    score: float
    id_article: str
    titre: str
    texte: str
    page: int
    livre: str
    chapitre: str


class SearchResponse(BaseModel):
    question: str
    resultats: list[SearchResultItem]


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=3)
    top_k: int = Field(default=4, ge=1, le=10)


class ChatResponse(BaseModel):
    question: str
    reponse: str
    sources: list[SourceItem]
    modele: str


# --- Pipeline d'ingestion (Services 1 à 4) ---

class ArticleItem(BaseModel):
    id_article: str
    titre_article: str = ""
    texte: str
    page_debut: int = 0
    page_fin: int = 0
    livre: str = ""
    chapitre: str = ""
    section: str = ""


class ExtractResponse(BaseModel):
    source: str
    total_articles: int
    articles: list[ArticleItem]


class SegmentRequest(BaseModel):
    articles: list[ArticleItem] | None = None


class SegmentResponse(BaseModel):
    source: str
    total_chunks: int
    chunks: list[dict]


class VectorizeRequest(BaseModel):
    chunks: list[dict]


class VectorizeResponse(BaseModel):
    total: int
    dimension: int
    model: str
    chunks: list[dict]


class IndexRequest(BaseModel):
    chunks: list[dict] | None = None
    reset: bool = False


class IndexResponse(BaseModel):
    collection: str
    total_indexed: int
    dimension: int
