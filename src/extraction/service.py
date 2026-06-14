"""Service 1 — Extraction du Code de la Famille (PDF → JSON structuré)."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import fitz


# Début typique du corps d'un article (après le titre)
_BODY_START = re.compile(
    r"^(La |Le |Les |L'|L\u2019|Un |Une |Est |En |Dans |Lorsque|Tout |Toute |Chaque |"
    r"Il |Ils |Elle |Nul |Nulle |Cependant|Sauf |Pour |Si |Afin |A |Au |Aux |"
    r"De |Des |Du |Cette |Ce |Ces |On |Par |Quel |Quelle |Sans |Tant |"
    r"Les |Nul autre|Nulle autre|Toutefois|Lorsqu\u2019|Quel que|"
    r"Les actes|Les futurs|Les époux|Les enfants|Les parents|Les héritiers|"
    r"Le mariage|Le divorce|La donation|La filiation|La personne|"
    r"L\u2019enfant|L\u2019officier|L\u2019adoption|L\u2019absence|"
    r"On peut|Peut |Doit |Sont |Seront |Serait |Peuvent )",
    re.IGNORECASE,
)

_ARTICLE_MARKER = re.compile(r"^Article (premier|\d+)\s*$", re.IGNORECASE)
_LIVRE_MARKER = re.compile(
    r"^LIVRE (?:PREMIER|[IVXLC]+|\d+)\s*$", re.IGNORECASE
)
_CHAPITRE_MARKER = re.compile(
    r"^CHAPITRE (?:PREMIER|[IVXLC]+|\d+)\s*$", re.IGNORECASE
)
_SECTION_MARKER = re.compile(
    r"^SECTION (?:PREMIERE|[IVXLC]+|\d+)", re.IGNORECASE
)
_PARAGRAPHE_MARKER = re.compile(
    r"^Paragraphe (?:PREMIER|[IVXLC]+|\d+)", re.IGNORECASE
)
_TITRE_MARKER = re.compile(r"^TITRE (?:PREMIER|[IVXLC]+|\d+)", re.IGNORECASE)
_SOUS_SECTION_MARKER = re.compile(
    r"^SOUS[- ]SECTION", re.IGNORECASE
)

_NOISE_LINES = {
    "sénégalais",
    "senegalais",
    "code de la famille",
}


@dataclass
class PageLine:
    page: int
    text: str


@dataclass
class ExtractionContext:
    livre: str = ""
    chapitre: str = ""
    section: str = ""
    titre: str = ""


@dataclass
class Article:
    id_article: str
    titre_article: str
    texte: str
    page_debut: int
    page_fin: int
    livre: str = ""
    chapitre: str = ""
    section: str = ""

    def to_dict(self) -> dict:
        return {
            "id_article": self.id_article,
            "titre_article": self.titre_article,
            "texte": self.texte,
            "page_debut": self.page_debut,
            "page_fin": self.page_fin,
            "livre": self.livre,
            "chapitre": self.chapitre,
            "section": self.section,
        }


class ExtractionService:
    """Extrait et structure les articles du Code de la Famille depuis un PDF."""

    def __init__(self, pdf_path: str | Path):
        self.pdf_path = Path(pdf_path)

    def extract(self) -> list[dict]:
        lines = self._extract_page_lines()
        articles = self._parse_articles(lines)
        return [a.to_dict() for a in articles]

    def extract_to_json(self, output_path: str | Path, indent: int = 2) -> Path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        articles = self.extract()
        payload = {
            "source": self.pdf_path.name,
            "total_articles": len(articles),
            "articles": articles,
        }
        output_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=indent),
            encoding="utf-8",
        )
        return output_path

    def _extract_page_lines(self) -> list[PageLine]:
        doc = fitz.open(self.pdf_path)
        result: list[PageLine] = []

        for page_index in range(doc.page_count):
            page_num = page_index + 1
            raw = doc[page_index].get_text()
            cleaned = self._clean_page_text(raw)
            for line in cleaned.splitlines():
                stripped = line.strip()
                if stripped:
                    result.append(PageLine(page=page_num, text=stripped))

        doc.close()
        return result

    def _clean_page_text(self, text: str) -> str:
        text = self._dehyphenate(text)
        lines = []
        for line in text.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.lower() in _NOISE_LINES:
                continue
            if re.match(r"^\d{1,3}$", stripped):
                continue
            lines.append(stripped)
        return "\n".join(lines)

    @staticmethod
    def _dehyphenate(text: str) -> str:
        return re.sub(r"(\w)-\n(\w)", r"\1\2", text)

    def _parse_articles(self, lines: list[PageLine]) -> list[Article]:
        articles: list[Article] = []
        ctx = ExtractionContext()
        i = 0
        n = len(lines)

        while i < n:
            line = lines[i].text

            livre_match = _LIVRE_MARKER.match(line)
            if livre_match:
                ctx.livre = self._collect_heading(lines, i, max_lines=3)
                i = self._skip_heading_lines(lines, i, ctx.livre)
                continue

            chapitre_match = _CHAPITRE_MARKER.match(line)
            if chapitre_match:
                ctx.chapitre = self._collect_heading(lines, i, max_lines=3)
                ctx.section = ""
                i = self._skip_heading_lines(lines, i, ctx.chapitre)
                continue

            if (
                _SECTION_MARKER.match(line)
                or _PARAGRAPHE_MARKER.match(line)
                or _TITRE_MARKER.match(line)
                or _SOUS_SECTION_MARKER.match(line)
            ):
                ctx.section = self._collect_heading(lines, i, max_lines=4)
                i = self._skip_heading_lines(lines, i, ctx.section)
                continue

            article_match = _ARTICLE_MARKER.match(line)
            if article_match:
                raw_id = article_match.group(1).lower()
                id_article = "1" if raw_id == "premier" else raw_id
                i += 1
                titre, body_lines, page_debut, page_fin, i = self._parse_article_body(
                    lines, i, ctx
                )
                articles.append(
                    Article(
                        id_article=id_article,
                        titre_article=titre,
                        texte=body_lines,
                        page_debut=page_debut,
                        page_fin=page_fin,
                        livre=ctx.livre,
                        chapitre=ctx.chapitre,
                        section=ctx.section,
                    )
                )
                continue

            i += 1

        return articles

    def _collect_heading(self, lines: list[PageLine], start: int, max_lines: int) -> str:
        parts = [lines[start].text]
        for j in range(start + 1, min(start + max_lines, len(lines))):
            nxt = lines[j].text
            if self._is_structural_marker(nxt):
                break
            if _ARTICLE_MARKER.match(nxt):
                break
            parts.append(nxt)
        return self._normalize_whitespace(" ".join(parts))

    def _skip_heading_lines(self, lines: list[PageLine], start: int, heading: str) -> int:
        consumed = 1
        rebuilt = lines[start].text
        while consumed < 5 and start + consumed < len(lines):
            if self._normalize_whitespace(rebuilt) == heading:
                return start + consumed
            nxt = lines[start + consumed].text
            if self._is_structural_marker(nxt) or _ARTICLE_MARKER.match(nxt):
                return start + consumed
            rebuilt = self._normalize_whitespace(rebuilt + " " + nxt)
            consumed += 1
        return start + consumed

    @staticmethod
    def _normalize_whitespace(text: str) -> str:
        return re.sub(r"\s+", " ", text).strip()

    def _is_structural_marker(self, line: str) -> bool:
        return bool(
            _LIVRE_MARKER.match(line)
            or _CHAPITRE_MARKER.match(line)
            or _SECTION_MARKER.match(line)
            or _PARAGRAPHE_MARKER.match(line)
            or _TITRE_MARKER.match(line)
            or _SOUS_SECTION_MARKER.match(line)
            or _ARTICLE_MARKER.match(line)
        )

    def _parse_article_body(
        self,
        lines: list[PageLine],
        start: int,
        ctx: ExtractionContext,
    ) -> tuple[str, str, int, int, int]:
        if start >= len(lines):
            return "", "", 0, 0, start

        title_parts: list[str] = []
        body_parts: list[str] = []
        page_debut = lines[start].page
        page_fin = page_debut
        i = start
        in_body = False

        while i < len(lines):
            text = lines[i].text
            page_fin = lines[i].page

            if _ARTICLE_MARKER.match(text):
                break

            if _LIVRE_MARKER.match(text):
                return (
                    self._finalize_article(title_parts, body_parts)
                    + (page_debut, page_fin, i)
                )

            if _CHAPITRE_MARKER.match(text):
                return (
                    self._finalize_article(title_parts, body_parts)
                    + (page_debut, page_fin, i)
                )

            if (
                _SECTION_MARKER.match(text)
                or _PARAGRAPHE_MARKER.match(text)
                or _TITRE_MARKER.match(text)
                or _SOUS_SECTION_MARKER.match(text)
            ):
                return (
                    self._finalize_article(title_parts, body_parts)
                    + (page_debut, page_fin, i)
                )

            if not in_body:
                if _BODY_START.match(text):
                    in_body = True
                    body_parts.append(text)
                elif len(title_parts) < 3:
                    title_parts.append(text)
                else:
                    in_body = True
                    body_parts.extend(title_parts)
                    title_parts = []
                    body_parts.append(text)
            else:
                body_parts.append(text)

            i += 1

        titre, texte = self._finalize_article(title_parts, body_parts)
        return titre, texte, page_debut, page_fin, i

    @staticmethod
    def _finalize_article(title_parts: list[str], body_parts: list[str]) -> tuple[str, str]:
        titre = ExtractionService._normalize_whitespace(" ".join(title_parts))
        texte = ExtractionService._normalize_whitespace(" ".join(body_parts))
        return titre, texte
