#!/usr/bin/env python
"""Génère le PowerPoint de soutenance — RAG Code de la Famille."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "presentation.pptx"

AUTHORS = (
    "Thierno Maadjou SOW\n"
    "Ahmadou Macka DIALLO\n"
    "Youssou NDIAYE"
)
AUTHORS_SHORT = "T. M. SOW · A. M. DIALLO · Y. NDIAYE — DITI5 IA Appliquée — ISI"

# Charte graphique (tons juridiques / institutionnels)
C_PRIMARY = RGBColor(0x1A, 0x36, 0x5C)      # Bleu marine
C_ACCENT = RGBColor(0x0E, 0x7C, 0x86)       # Teal
C_TEXT = RGBColor(0x1E, 0x29, 0x3B)          # Texte foncé
C_MUTED = RGBColor(0x64, 0x74, 0x8B)         # Gris
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_LIGHT = RGBColor(0xF1, 0xF5, 0xF9)
C_SUCCESS = RGBColor(0x05, 0x96, 0x69)


def set_slide_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_footer(slide, text: str, slide_num: int, total: int) -> None:
    box = slide.shapes.add_textbox(Inches(0.5), Inches(7.05), Inches(9), Inches(0.35))
    tf = box.text_frame
    p = tf.paragraphs[0]
    p.text = f"{text}  |  {slide_num}/{total}"
    p.font.size = Pt(9)
    p.font.color.rgb = C_MUTED
    p.alignment = PP_ALIGN.RIGHT


def add_title_bar(slide, title: str, subtitle: str = "") -> None:
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(10), Inches(1.15))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_PRIMARY
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.22), Inches(8.9), Inches(0.75))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = C_WHITE

    if subtitle:
        sb = slide.shapes.add_textbox(Inches(0.55), Inches(1.25), Inches(8.9), Inches(0.4))
        sp = sb.text_frame.paragraphs[0]
        sp.text = subtitle
        sp.font.size = Pt(14)
        sp.font.color.rgb = C_ACCENT
        sp.font.bold = True


def add_bullets(slide, items: list[str], top: float = 1.75, left: float = 0.7,
               width: float = 8.6, size: int = 18, bold_first: bool = False) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(5.2))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.size = Pt(size)
        p.font.color.rgb = C_TEXT
        p.space_after = Pt(10)
        if bold_first and i == 0:
            p.font.bold = True


def add_table(slide, headers: list[str], rows: list[list[str]],
              top: float, left: float = 0.5, width: float = 9.0,
              col_widths: list[float] | None = None) -> None:
    n_rows = len(rows) + 1
    n_cols = len(headers)
    table_shape = slide.shapes.add_table(n_rows, n_cols, Inches(left), Inches(top),
                                       Inches(width), Inches(0.35 * n_rows + 0.2))
    table = table_shape.table

    if col_widths:
        for i, w in enumerate(col_widths):
            table.columns[i].width = Inches(w)

    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_PRIMARY
        p = cell.text_frame.paragraphs[0]
        p.font.bold = True
        p.font.size = Pt(11)
        p.font.color.rgb = C_WHITE

    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            cell = table.cell(i, j)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(10)
            p.font.color.rgb = C_TEXT
            if i % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = C_LIGHT


def add_notes(slide, notes: str) -> None:
    slide.notes_slide.notes_text_frame.text = notes


def slide_title(prs, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_PRIMARY)

    tb = slide.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(8.4), Inches(1.5))
    p = tb.text_frame.paragraphs[0]
    p.text = "RAG Code de la Famille"
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.color.rgb = C_WHITE
    p.alignment = PP_ALIGN.CENTER

    sb = slide.shapes.add_textbox(Inches(0.8), Inches(3.5), Inches(8.4), Inches(0.8))
    sp = sb.text_frame.paragraphs[0]
    sp.text = "Assistant juridique intelligent\nCode de la Famille sénégalais"
    sp.font.size = Pt(22)
    sp.font.color.rgb = RGBColor(0xBF, 0xDB, 0xFE)
    sp.alignment = PP_ALIGN.CENTER

    meta = slide.shapes.add_textbox(Inches(0.8), Inches(5.2), Inches(8.4), Inches(1.6))
    mp = meta.text_frame.paragraphs[0]
    mp.text = f"{AUTHORS}\nDITI5 — IA Appliquée — ISI\nJuin 2026"
    mp.font.size = Pt(16)
    mp.font.color.rgb = C_WHITE
    mp.alignment = PP_ALIGN.CENTER

    add_notes(slide,
        "Se présenter brièvement. Annoncer le plan : contexte → solution → architecture → démo → résultats.\n\n"
        "Pitch : « Assistant juridique RAG qui permet de poser des questions en français sur le Code de la Famille "
        "et d'obtenir une réponse sourcée et vérifiable dans le PDF officiel. »")


def slide_agenda(prs, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_WHITE)
    add_title_bar(slide, "Plan de la présentation")
    items = [
        "1. Contexte et problématique",
        "2. Objectifs du projet",
        "3. Solution proposée — RAG",
        "4. Architecture globale",
        "5. Les 6 services REST",
        "6. Stack technique & interface",
        "7. Démonstration live",
        "8. Résultats, difficultés & perspectives",
    ]
    add_bullets(slide, items, top=1.85, size=20)
    add_footer(slide, "RAG Code de la Famille — ISI", 2, total)
    add_notes(slide, "Durée totale : ~20 min + 5 min démo + questions.")


def slide_contexte(prs, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_WHITE)
    add_title_bar(slide, "Contexte et problématique")
    add_bullets(slide, [
        "Le Code de la Famille sénégalais — 852 articles, texte juridique dense",
        "Consultation PDF difficile pour le grand public",
        "Recherche par mots-clés insuffisante (synonymes, formulations variées)",
        "Risque d'interprétation sans citation exacte de l'article",
        "Opportunité : combiner recherche sémantique + génération de langage (RAG)",
        "Garantir la traçabilité : chaque réponse → article + page PDF",
    ], top=1.75)
    add_footer(slide, "RAG Code de la Famille — ISI", 3, total)
    add_notes(slide,
        "Public cible : citoyen, étudiant en droit, professionnel.\n"
        "Question clé : « Comment trouver rapidement l'article exact ? »\n"
        "Ce n'est PAS un avocat virtuel — outil d'aide à la consultation.")


def slide_objectifs(prs, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_WHITE)
    add_title_bar(slide, "Objectifs du projet")
    add_table(slide,
        ["Objectif", "Indicateur de succès"],
        [
            ["Comprendre une question en langage naturel", "Interface chat en français"],
            ["Retrouver les articles pertinents", "Top-K avec score de similarité"],
            ["Générer une réponse structurée", "Markdown + citations d'articles"],
            ["Permettre la vérification", "Lien direct vers la page PDF"],
            ["Respecter le cahier des charges", "6 services REST indépendants"],
            ["Déployer facilement", "Docker Compose — une commande"],
        ],
        top=1.75, col_widths=[4.2, 4.8])
    add_footer(slide, "RAG Code de la Famille — ISI", 4, total)
    add_notes(slide, "Mentionner la contrainte anti-hallucination : le LLM ne répond qu'à partir des articles retrouvés.")


def slide_rag(prs, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_WHITE)
    add_title_bar(slide, "Solution proposée", "Retrieval-Augmented Generation (RAG)")
    add_bullets(slide, [
        "RAG = Retrouver puis Générer (pas un chatbot générique)",
        "Phase offline : PDF → extraction → chunks → embeddings → ChromaDB",
        "Phase online : question → recherche vectorielle → prompt → réponse LLM",
        "",
        "Chiffres clés :",
        "• 852 articles indexés  •  e5-large (1024 dim)  •  Claude Sonnet 4",
    ], top=1.75)
    # Flux simplifié
    flow = slide.shapes.add_textbox(Inches(0.7), Inches(4.5), Inches(8.6), Inches(1.8))
    fp = flow.text_frame.paragraphs[0]
    fp.text = ("Question  →  Recherche vectorielle  →  Articles pertinents  →  "
               "Prompt enrichi  →  LLM  →  Réponse sourcée")
    fp.font.size = Pt(14)
    fp.font.color.rgb = C_ACCENT
    fp.font.bold = True
    fp.alignment = PP_ALIGN.CENTER
    add_footer(slide, "RAG Code de la Famille — ISI", 5, total)
    add_notes(slide,
        "« On ne demande pas au LLM de connaître la loi par cœur — on lui fournit les bons articles "
        "au moment de la question. »")


def slide_architecture(prs, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_WHITE)
    add_title_bar(slide, "Architecture globale")
    add_bullets(slide, [
        "Utilisateur  →  Frontend React (port 8080)  →  Backend FastAPI (port 8000)",
        "Backend  →  ChromaDB (852 vecteurs) + API Claude + PDF source",
        "",
        "Deux conteneurs Docker :",
        "• rag-frontend : chat + visionneuse PDF + proxy Nginx",
        "• rag-backend : pipeline RAG, 6 services REST, index vectoriel",
    ], top=1.75)
    add_table(slide,
        ["Composant", "Technologie", "Rôle"],
        [
            ["Frontend", "React + Nginx", "Interface utilisateur, proxy API/PDF"],
            ["Backend", "Python + FastAPI", "6 services REST, orchestration RAG"],
            ["Vector DB", "ChromaDB", "Recherche sémantique (cosinus)"],
            ["LLM", "Claude Sonnet 4", "Génération de réponses sourcées"],
        ],
        top=4.0, col_widths=[2.0, 2.5, 4.5])
    add_footer(slide, "RAG Code de la Famille — ISI", 6, total)
    add_notes(slide, "Insister sur la séparation des responsabilités : UI ≠ logique métier ≠ stockage.")


def slide_services(prs, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_WHITE)
    add_title_bar(slide, "Les 6 services REST", "Conformité cahier des charges ISI")
    add_table(slide,
        ["#", "Service", "Endpoint", "Rôle"],
        [
            ["1", "Extraction", "POST /api/extract", "PDF → JSON (852 articles)"],
            ["2", "Segmentation", "POST /api/segment", "Articles → chunks"],
            ["3", "Vectorisation", "POST /api/vectorize", "Chunks → embeddings"],
            ["4", "Indexation", "POST /api/index", "Embeddings → ChromaDB"],
            ["5", "Recherche", "POST /api/search", "Question → top-K articles"],
            ["6", "Réponse", "POST /api/chat", "Question → réponse + sources"],
        ],
        top=1.65, col_widths=[0.5, 1.5, 2.5, 4.5])
    note = slide.shapes.add_textbox(Inches(0.5), Inches(5.8), Inches(9), Inches(0.6))
    np = note.text_frame.paragraphs[0]
    np.text = "Ingestion (1→4) au démarrage Docker  |  Requête (5→6) à chaque question  |  Swagger : localhost:8000/docs"
    np.font.size = Pt(11)
    np.font.color.rgb = C_ACCENT
    np.font.bold = True
    add_footer(slide, "RAG Code de la Famille — ISI", 7, total)
    add_notes(slide,
        "Cœur de la conformité ISI. Chaque service = module Python indépendant (src/extraction/, …).")


def slide_stack(prs, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_WHITE)
    add_title_bar(slide, "Stack technique")
    add_table(slide,
        ["Couche", "Technologie", "Usage"],
        [
            ["Backend", "Python 3.12 + FastAPI", "API REST, validation Pydantic"],
            ["Extraction", "PyMuPDF", "PDF → JSON structuré"],
            ["Embeddings", "sentence-transformers (e5-large)", "Vecteurs multilingues 1024 dim"],
            ["Vector DB", "ChromaDB", "Index persistant, similarité cosinus"],
            ["LLM", "Anthropic Claude", "Génération de réponses"],
            ["Frontend", "React 19 + Vite + Nginx", "Chat, Markdown, visionneuse PDF"],
            ["DevOps", "Docker Compose", "Healthchecks, volumes persistants"],
        ],
        top=1.65, col_widths=[1.8, 3.2, 4.0])
    add_footer(slide, "RAG Code de la Famille — ISI", 8, total)
    add_notes(slide,
        "e5-large : recommandé cahier des charges, excellent en français.\n"
        "ChromaDB : embarqué, sans infra cloud. PyTorch CPU-only dans Docker.")


def slide_ui(prs, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_WHITE)
    add_title_bar(slide, "Interface utilisateur")
    add_bullets(slide, [
        "1. Ouvrir http://localhost:8080",
        "2. Poser une question en français (langage naturel)",
        "3. Lire la réponse structurée (Markdown + citations)",
        "4. Cliquer sur une source → PDF à la page exacte",
        "5. Naviguer dans la visionneuse PDF intégrée",
        "",
        "Historique session  •  Scores de pertinence  •  Réponses Markdown avec citations",
    ], top=1.75, size=19)
    add_footer(slide, "RAG Code de la Famille — ISI", 9, total)
    add_notes(slide,
        "Insister sur la vérifiable : l'utilisateur contrôle toujours la source primaire.\n"
        "Disclaimer : aide à la consultation, pas un avis juridique.")


def slide_demo(prs, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_ACCENT)
    tb = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(8), Inches(2))
    p = tb.text_frame.paragraphs[0]
    p.text = "Démonstration live"
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = C_WHITE
    p.alignment = PP_ALIGN.CENTER

    sb = slide.shapes.add_textbox(Inches(1), Inches(4.5), Inches(8), Inches(1.5))
    sp = sb.text_frame.paragraphs[0]
    sp.text = ("http://localhost:8080\n\n"
               "Questions : âge du mariage  •  causes du divorce  •  adoption plénière")
    sp.font.size = Pt(18)
    sp.font.color.rgb = C_WHITE
    sp.alignment = PP_ALIGN.CENTER

    add_notes(slide,
        "SCÉNARIO DÉMO (5 min) :\n"
        "1. Montrer l'interface et le message de bienvenue\n"
        "2. « Quelles sont les conditions d'âge pour se marier au Sénégal ? » → Art. 111\n"
        "3. Cliquer source → PDF page 22\n"
        "4. « Quelles sont les causes du divorce ? » → Art. 166\n"
        "5. (Optionnel) Swagger localhost:8000/docs\n\n"
        "PLAN B : scripts/chat.py ou captures d'écran")


def slide_resultats(prs, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_WHITE)
    add_title_bar(slide, "Résultats et validation")
    add_table(slide,
        ["Métrique", "Valeur"],
        [
            ["Articles extraits", "852"],
            ["Chunks indexés", "852"],
            ["Dimension embeddings", "1024"],
            ["Tests conformité", "6/6 endpoints, 12/12 fichiers"],
            ["Tests frontend", "3/3 scénarios OK"],
            ["Modèle LLM", "claude-sonnet-4-20250514"],
        ],
        top=1.65, col_widths=[4.5, 4.5])
    add_table(slide,
        ["Question testée", "Article top-1", "Score"],
        [
            ["Conditions d'âge pour se marier", "Art. 111 — Sexe et âge", "0,86"],
            ["Causes du divorce", "Art. 166 — Causes du divorce", "0,85"],
            ["Adoption plénière", "Art. 539 — Adoption plénière", "0,86"],
        ],
        top=4.35, col_widths=[4.0, 3.5, 1.5])
    add_footer(slide, "RAG Code de la Famille — ISI", 11, total)
    add_notes(slide, "Scores cosinus > 0,84 = bonne adéquation sémantique. Proposer test_conformite.py si le jury le souhaite.")


def slide_difficultes(prs, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_WHITE)
    add_title_bar(slide, "Difficultés rencontrées et solutions")
    add_table(slide,
        ["Difficulté", "Solution retenue"],
        [
            ["Extraction PDF (structure complexe)", "PyMuPDF + regex Livre/Chapitre/Article"],
            ["ChromaDB Windows/Linux", "Volume Docker nommé (chroma_data)"],
            ["Visionneuse PDF (worker .mjs)", "Worker PDF.js intégré au bundle JS"],
            ["Port 5173 bloqué (WSL Windows)", "Frontend sur port 8080"],
            ["Build Docker lent (PyTorch CUDA)", "PyTorch CPU-only, timeout pip 300s"],
            ["Hallucinations LLM", "Prompt strict + top-K limité + température 0,2"],
        ],
        top=1.65, col_widths=[4.0, 5.0])
    add_footer(slide, "RAG Code de la Famille — ISI", 12, total)
    add_notes(slide, "Montrer qu'on a itéré et résolu de vrais problèmes d'intégration. 1 phrase par ligne.")


def slide_conclusion(prs, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_WHITE)
    add_title_bar(slide, "Conclusion et perspectives")
    add_bullets(slide, [
        "Livré : assistant RAG fonctionnel, 6 services REST, interface web complète",
        "Documentation : README, architecture (arc42/C4), présentation",
        "",
        "Perspectives :",
        "• Authentification & journalisation",
        "• Mise à jour automatique du corpus législatif",
        "• Évaluation RAGAS / benchmarks juridiques",
        "• Support multilingue (wolof)  •  Déploiement cloud HTTPS",
    ], top=1.75, size=18)
    add_footer(slide, "RAG Code de la Famille — ISI", 13, total)
    add_notes(slide,
        "Terminer positivement. Inviter le jury à poser une question en direct dans le chatbot.\n"
        "« Merci pour votre attention. Nous sommes disponibles pour vos questions. »")


def slide_questions(prs, total: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_PRIMARY)
    tb = slide.shapes.add_textbox(Inches(1), Inches(2.8), Inches(8), Inches(1.5))
    p = tb.text_frame.paragraphs[0]
    p.text = "Merci pour votre attention"
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = C_WHITE
    p.alignment = PP_ALIGN.CENTER

    sb = slide.shapes.add_textbox(Inches(1), Inches(4.5), Inches(8), Inches(1))
    sp = sb.text_frame.paragraphs[0]
    sp.text = "Questions ?"
    sp.font.size = Pt(32)
    sp.font.color.rgb = RGBColor(0xBF, 0xDB, 0xFE)
    sp.alignment = PP_ALIGN.CENTER

    links = slide.shapes.add_textbox(Inches(1), Inches(5.8), Inches(8), Inches(0.8))
    lp = links.text_frame.paragraphs[0]
    lp.text = f"Chat : localhost:8080  |  API : localhost:8000/docs\n{AUTHORS_SHORT}"
    lp.font.size = Pt(14)
    lp.font.color.rgb = C_MUTED
    lp.alignment = PP_ALIGN.CENTER

    add_notes(slide,
        "Q&A anticipées — voir docs/presentation.md section 6.\n"
        "Messages clés : RAG (pas chatbot générique), traçabilité, 6 services REST, vérifiable, déployable.")


def build_presentation() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    total = 14
    slide_title(prs, total)
    slide_agenda(prs, total)
    slide_contexte(prs, total)
    slide_objectifs(prs, total)
    slide_rag(prs, total)
    slide_architecture(prs, total)
    slide_services(prs, total)
    slide_stack(prs, total)
    slide_ui(prs, total)
    slide_demo(prs, total)
    slide_resultats(prs, total)
    slide_difficultes(prs, total)
    slide_conclusion(prs, total)
    slide_questions(prs, total)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT))
    return OUTPUT


if __name__ == "__main__":
    path = build_presentation()
    print(f"✓ Présentation générée : {path}")
    print(f"  Slides : 14  |  Notes orateur incluses")
