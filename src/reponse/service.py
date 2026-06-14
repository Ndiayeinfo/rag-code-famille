"""Service 6 — Génération de réponses juridiques via LLM."""

from __future__ import annotations

from src.config import PDF_FILENAME
from src.reponse.llm import LlmClient
from src.reponse.prompts import formater_contexte


class ReponseService:
    """Synthétise une réponse sourcée à partir des articles retrouvés."""

    def __init__(self, llm: LlmClient | None = None):
        self.llm = llm or LlmClient()

    def generer(self, question: str, articles: list[dict]) -> dict:
        if not articles:
            return {
                "question": question,
                "reponse": (
                    "Je n'ai trouvé aucun article pertinent dans le Code de la Famille "
                    "pour répondre à cette question. Veuillez reformuler ou préciser votre demande."
                ),
                "sources": [],
                "modele": "aucun",
            }

        if not self.llm.is_available:
            return self._generer_sans_llm(question, articles)

        contexte = formater_contexte(articles)
        reponse = self.llm.generer(question, contexte)
        sources = [self._build_source(art) for art in articles]

        return {
            "question": question,
            "reponse": reponse.strip(),
            "sources": sources,
            "modele": f"{self.llm.provider}:{self.llm.model}",
        }

    def _generer_sans_llm(self, question: str, articles: list[dict]) -> dict:
        """Fallback sans LLM : synthèse directe à partir des articles retrouvés."""
        principal = articles[0]
        intro = (
            f"Sur la base du Code de la Famille sénégalais, voici les éléments pertinents "
            f"trouvés pour votre question :\n\n"
            f"**Article {principal['id_article']} — {principal.get('titre', '')}** "
            f"(page {principal['page']})\n"
            f"{principal['texte']}\n"
        )
        if len(articles) > 1:
            intro += "\n**Autres articles connexes :**\n"
            for art in articles[1:]:
                intro += (
                    f"- Art. {art['id_article']} — {art.get('titre', '')} "
                    f"(page {art['page']})\n"
                )

        intro += (
            "\n_Note : réponse générée en mode retrieval-only. "
            "Ajoutez ANTHROPIC_API_KEY ou OPENAI_API_KEY dans .env pour activer le LLM._"
        )
        return {
            "question": question,
            "reponse": intro,
            "sources": [self._build_source(art) for art in articles],
            "modele": "retrieval-only",
        }

    @staticmethod
    def _build_source(article: dict) -> dict:
        page = article["page"]
        return {
            "id_article": article["id_article"],
            "titre": article.get("titre") or "",
            "page": page,
            "score": article.get("score", 0),
            "livre": article.get("livre", ""),
            "lien_pdf": f"/documents/{PDF_FILENAME}#page={page}",
        }
