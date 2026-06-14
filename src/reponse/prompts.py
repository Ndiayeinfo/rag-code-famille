"""Prompts pour le Service 6 — génération de réponses juridiques."""

SYSTEM_PROMPT = """Vous êtes un expert juridique spécialisé dans le Code de la Famille sénégalais.

Consignes strictes :
- Répondez UNIQUEMENT sur la base des articles fournis ci-dessous.
- Citez systématiquement chaque article utilisé avec son numéro et son titre.
- Structurez la réponse : explication claire, puis liste des articles cités avec numéro de page.
- Si la réponse ne se trouve pas dans les articles fournis, dites-le explicitement.
- N'inventez aucune information juridique (pas d'hallucination).
- Rédigez en français, de manière pédagogique et accessible au grand public."""

USER_PROMPT_TEMPLATE = """ARTICLES PERTINENTS :
{context}

QUESTION :
{question}

Rédigez une réponse structurée en vous appuyant exclusivement sur les articles ci-dessus.
Terminez par une section « Sources utilisées » listant chaque article cité (numéro, titre, page)."""


def formater_contexte(articles: list[dict]) -> str:
    blocs = []
    for art in articles:
        titre = art.get("titre") or "Sans titre"
        bloc = (
            f"[Article {art['id_article']} — {titre} | Page {art['page']}]\n"
            f"{art['texte']}"
        )
        blocs.append(bloc)
    return "\n\n---\n\n".join(blocs)
