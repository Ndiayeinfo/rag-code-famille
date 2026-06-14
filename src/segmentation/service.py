"""Service 2 — Segmentation des articles en chunks."""

from __future__ import annotations

import json
import re
from pathlib import Path

from src.config import ARTICLES_JSON, CHUNKS_JSON, MAX_CHUNK_TOKENS, OVERLAP_TOKENS


class SegmentationService:
    """Découpe les articles en chunks adaptés à la vectorisation."""

    def __init__(
        self,
        max_tokens: int = MAX_CHUNK_TOKENS,
        overlap_tokens: int = OVERLAP_TOKENS,
    ):
        self.max_tokens = max_tokens
        self.overlap_tokens = overlap_tokens

    def segment_from_file(self, articles_path: Path = ARTICLES_JSON) -> list[dict]:
        payload = json.loads(articles_path.read_text(encoding="utf-8"))
        return self.segment(payload["articles"])

    def segment(self, articles: list[dict]) -> list[dict]:
        chunks: list[dict] = []
        for article in articles:
            chunks.extend(self._segment_article(article))
        return chunks

    def segment_to_json(
        self,
        articles_path: Path = ARTICLES_JSON,
        output_path: Path = CHUNKS_JSON,
    ) -> Path:
        chunks = self.segment_from_file(articles_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "source": articles_path.name,
            "total_chunks": len(chunks),
            "chunks": chunks,
        }
        output_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return output_path

    def _segment_article(self, article: dict) -> list[dict]:
        id_article = article["id_article"]
        titre = article.get("titre_article", "")
        corps = article.get("texte", "").strip()

        if not corps:
            return []

        texte_enrichi = self._build_chunk_text(id_article, titre, corps)
        tokens = self._estimate_tokens(texte_enrichi)

        if tokens <= self.max_tokens:
            return [self._make_chunk(article, texte_enrichi, tokens, chunk_index=1)]

        segments = self._split_long_text(corps)
        result = []
        for idx, segment in enumerate(segments, start=1):
            chunk_text = self._build_chunk_text(id_article, titre, segment)
            result.append(
                self._make_chunk(
                    article,
                    chunk_text,
                    self._estimate_tokens(chunk_text),
                    chunk_index=idx,
                )
            )
        return result

    @staticmethod
    def _build_chunk_text(id_article: str, titre: str, corps: str) -> str:
        header = f"Article {id_article}"
        if titre:
            header += f" — {titre}"
        return f"{header}\n{corps}"

    def _make_chunk(
        self,
        article: dict,
        texte: str,
        tokens: int,
        chunk_index: int,
    ) -> dict:
        id_article = article["id_article"]
        return {
            "chunk_id": f"art_{id_article}_chunk_{chunk_index}",
            "id_article": id_article,
            "titre_article": article.get("titre_article", ""),
            "texte": texte,
            "page_debut": article.get("page_debut", 0),
            "page_fin": article.get("page_fin", 0),
            "page": article.get("page_debut", 0),
            "livre": article.get("livre", ""),
            "chapitre": article.get("chapitre", ""),
            "section": article.get("section", ""),
            "tokens": tokens,
        }

    def _split_long_text(self, text: str) -> list[str]:
        sentences = re.split(r"(?<=[.;])\s+", text)
        if len(sentences) <= 1:
            sentences = re.split(r"\s+", text)

        segments: list[str] = []
        current: list[str] = []
        current_tokens = 0

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            sentence_tokens = self._estimate_tokens(sentence)

            if current_tokens + sentence_tokens > self.max_tokens and current:
                segments.append(" ".join(current))
                overlap = self._tail_overlap(current)
                current = overlap + [sentence]
                current_tokens = self._estimate_tokens(" ".join(current))
            else:
                current.append(sentence)
                current_tokens += sentence_tokens

        if current:
            segments.append(" ".join(current))

        return segments or [text]

    def _tail_overlap(self, sentences: list[str]) -> list[str]:
        overlap: list[str] = []
        tokens = 0
        for sentence in reversed(sentences):
            sentence_tokens = self._estimate_tokens(sentence)
            if tokens + sentence_tokens > self.overlap_tokens:
                break
            overlap.insert(0, sentence)
            tokens += sentence_tokens
        return overlap

    @staticmethod
    def _estimate_tokens(text: str) -> int:
        return max(1, int(len(text.split()) * 1.3))
