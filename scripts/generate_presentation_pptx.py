#!/usr/bin/env python
"""Génère le rapport de présentation PowerPoint (.pptx) du projet RAG."""

from __future__ import annotations

import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "Rapport_Presentation_RAG_Code_Famille.pptx"

AUTHORS = (
    "Thierno Maadjou SOW\n"
    "Ahmadou Macka DIALLO\n"
    "Youssou NDIAYE"
)
AUTHORS_SHORT = "T. M. SOW · A. M. DIALLO · Y. NDIAYE — DITI5 IA Appliquée — ISI"

# Charte graphique — tons juridiques / institutionnels
COLOR_PRIMARY = RGBColor(0x1A, 0x36, 0x5D)      # Bleu marine
COLOR_ACCENT = RGBColor(0xC9, 0xA2, 0x27)       # Or
COLOR_TEXT = RGBColor(0x2D, 0x37, 0x48)          # Gris foncé
COLOR_MUTED = RGBColor(0x71, 0x85, 0x9A)         # Gris moyen
COLOR_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
COLOR_LIGHT = RGBColor(0xF7, 0xFA, 0xFC)         # Fond clair
COLOR_SUCCESS = RGBColor(0x27, 0x6B, 0x49)


def _set_notes(slide, text: str) -> None:
    notes = slide.notes_slide.notes_text_frame
    notes.text = text.strip()


def _add_footer(slide, page: int, total: int) -> None:
    left = Inches(0.5)
    top = Inches(7.05)
    width = Inches(9)
    height = Inches(0.35)
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.text = f"RAG Code de la Famille — ISI DITI5 IA Appliquée    |    {page} / {total}"
    p = tf.paragraphs[0]
    p.font.size = Pt(9)
    p.font.color.rgb = COLOR_MUTED
    p.alignment = PP_ALIGN.RIGHT


def _add_title_bar(slide, title: str, subtitle: str | None = None) -> None:
    bar = slide.shapes.add_shape(
        1, Inches(0), Inches(0), Inches(10), Inches(1.15)  # MSO_SHAPE.RECTANGLE = 1
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = COLOR_PRIMARY
    bar.line.fill.background()

    accent = slide.shapes.add_shape(1, Inches(0), Inches(1.15), Inches(10), Inches(0.06))
    accent.fill.solid()
    accent.fill.fore_color.rgb = COLOR_ACCENT
    accent.line.fill.background()

    title_box = slide.shapes.add_textbox(Inches(0.55), Inches(0.22), Inches(8.9), Inches(0.65))
    tf = title_box.text_frame
    tf.text = title
    p = tf.paragraphs[0]
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE

    if subtitle:
        sub_box = slide.shapes.add_textbox(Inches(0.55), Inches(1.35), Inches(8.9), Inches(0.4))
        stf = sub_box.text_frame
        stf.text = subtitle
        sp = stf.paragraphs[0]
        sp.font.size = Pt(14)
        sp.font.color.rgb = COLOR_MUTED


def _add_bullets(
    slide,
    items: list[str],
    top: float = 1.75,
    left: float = 0.65,
    width: float = 8.7,
    height: float = 5.0,
    font_size: int = 18,
    level0_bold: bool = False,
) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.size = Pt(font_size)
        p.font.color.rgb = COLOR_TEXT
        p.space_after = Pt(10)
        if level0_bold and item.endswith(":"):
            p.font.bold = True


def _add_table_slide(
    prs: Presentation,
    title: str,
    headers: list[str],
    rows: list[list[str]],
    notes: str,
    col_widths: list[float] | None = None,
) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_title_bar(slide, title)

    n_rows = len(rows) + 1
    n_cols = len(headers)
    table_shape = slide.shapes.add_table(
        n_rows, n_cols, Inches(0.45), Inches(1.65), Inches(9.1), Inches(0.35 * n_rows + 0.5)
    )
    table = table_shape.table

    if col_widths:
        for i, w in enumerate(col_widths):
            table.columns[i].width = Inches(w)

    for j, header in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = header
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_PRIMARY
        for p in cell.text_frame.paragraphs:
            p.font.bold = True
            p.font.size = Pt(11)
            p.font.color.rgb = COLOR_WHITE
            p.alignment = PP_ALIGN.CENTER
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE

    for i, row in enumerate(rows, start=1):
        for j, value in enumerate(row):
            cell = table.cell(i, j)
            cell.text = value
            if i % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLOR_LIGHT
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(10)
                p.font.color.rgb = COLOR_TEXT
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE

    _set_notes(slide, notes)


def build_presentation() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    total_slides = 15

    # --- Slide 1 : Titre ---
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(10), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = COLOR_PRIMARY
    bg.line.fill.background()

    stripe = slide.shapes.add_shape(1, Inches(0), Inches(3.8), Inches(10), Inches(0.08))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = COLOR_ACCENT
    stripe.line.fill.background()

    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(8.4), Inches(1.2))
    tf = title_box.text_frame
    tf.text = "RAG Code de la Famille"
    p = tf.paragraphs[0]
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE

    sub = tf.add_paragraph()
    sub.text = "Assistant juridique intelligent"
    sub.font.size = Pt(22)
    sub.font.color.rgb = COLOR_ACCENT

    info = slide.shapes.add_textbox(Inches(0.8), Inches(4.2), Inches(8.4), Inches(2))
    itf = info.text_frame
    itf.text = AUTHORS
    for line in ["DITI5 — IA Appliquée — ISI", "Juin 2026", "Projet RAG — Code de la Famille sénégalais"]:
        para = itf.add_paragraph()
        para.text = line
    for para in itf.paragraphs:
        para.font.size = Pt(16)
        para.font.color.rgb = COLOR_WHITE
        para.space_after = Pt(6)

    _set_notes(
        slide,
        "Pitch 30 s : présenter le projet comme un assistant juridique sourcé et vérifiable. "
        "Annoncer le plan : contexte → solution → architecture → démo → résultats.",
    )
    _add_footer(slide, 1, total_slides)

    # --- Slide 2 : Plan ---
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_title_bar(slide, "Plan de la présentation", "Durée estimée : 20 minutes + démonstration")
    _add_bullets(
        slide,
        [
            "1. Contexte et problématique",
            "2. Objectifs du projet",
            "3. Solution proposée — architecture RAG",
            "4. Architecture technique et 6 services REST",
            "5. Stack technologique et interface utilisateur",
            "6. Démonstration live",
            "7. Résultats, validation et perspectives",
            "8. Questions / échanges",
        ],
        font_size=20,
    )
    _set_notes(slide, "Présenter le fil conducteur. Insister sur la démo live et la conformité au cahier des charges.")
    _add_footer(slide, 2, total_slides)

    # --- Slide 3 : Contexte ---
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_title_bar(slide, "Contexte et problématique")
    _add_bullets(
        slide,
        [
            "Le Code de la Famille sénégalais :",
            "   • Texte fondateur du droit familial — 852 articles",
            "   • Structure complexe : livres, titres, chapitres",
            "   • PDF dense, difficile à consulter pour le grand public",
            "",
            "Problèmes identifiés :",
            "   • Recherche par mots-clés insuffisante (synonymes, reformulations)",
            "   • Risque d'interprétation sans citation exacte",
            "   • Consultation PDF peu ergonomique",
            "",
            "Opportunité IA : RAG = recherche sémantique + génération sourcée",
        ],
        font_size=16,
    )
    _set_notes(
        slide,
        "Public cible : citoyen, étudiant, professionnel. "
        "Question clé : comment trouver l'article exact ? "
        "Préciser : outil d'aide à la consultation, pas un avocat virtuel.",
    )
    _add_footer(slide, 3, total_slides)

    # --- Slide 4 : Objectifs ---
    _add_table_slide(
        prs,
        "Objectifs du projet",
        ["Objectif", "Indicateur de succès"],
        [
            ["Comprendre une question en langage naturel", "Interface chat en français"],
            ["Retrouver les articles pertinents", "Top-K avec score de similarité"],
            ["Générer une réponse structurée", "Réponse Markdown + citations"],
            ["Permettre la vérification", "Lien direct vers la page PDF"],
            ["Respecter le cahier des charges", "6 services REST indépendants"],
            ["Déployer facilement", "Docker Compose en une commande"],
        ],
        notes="Distinguer objectifs fonctionnels et techniques. Anti-hallucination : LLM limité au corpus retrouvé.",
        col_widths=[4.2, 4.9],
    )
    _add_footer(prs.slides[-1], 4, total_slides)

    # --- Slide 5 : RAG ---
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_title_bar(slide, "Solution proposée : le RAG", "Retrieval-Augmented Generation")
    _add_bullets(
        slide,
        [
            "Principe : RETROUVER les articles pertinents, puis GÉNÉRER la réponse",
            "",
            "Flux en ligne :",
            "   Question → Recherche vectorielle → Articles → Prompt enrichi → LLM → Réponse sourcée",
            "",
            "Phase offline (ingestion) :",
            "   PDF → Extraction → Segmentation → Vectorisation → ChromaDB",
            "",
            "Chiffres clés :",
            "   • 852 articles indexés",
            "   • Embedding : multilingual-e5-large (1024 dim.)",
            "   • LLM : Claude Sonnet 4",
        ],
        font_size=17,
    )
    _set_notes(
        slide,
        "Le LLM ne connaît pas la loi par cœur : on lui fournit les bons articles au moment de la question. "
        "Différence avec un chatbot générique.",
    )
    _add_footer(slide, 5, total_slides)

    # --- Slide 6 : Architecture ---
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_title_bar(slide, "Architecture globale", "Vue conteneurs — modèle C4")
    _add_bullets(
        slide,
        [
            "Utilisateur",
            "      ↓  http://localhost:8080",
            "Frontend React + Nginx (rag-frontend)",
            "      ↓  /api/chat  ·  /documents/",
            "Backend FastAPI (rag-backend) — port 8000",
            "      ↓                    ↓              ↓",
            "  ChromaDB          API Claude      PDF source",
            "  (852 vecteurs)    (Anthropic)     CODE-DE-LA-FAMILLE.pdf",
            "",
            "Séparation des responsabilités : UI ≠ logique métier ≠ stockage",
        ],
        font_size=16,
        top=1.55,
    )
    _set_notes(slide, "Deux conteneurs Docker. Volumes persistants pour ChromaDB et cache HuggingFace.")
    _add_footer(slide, 6, total_slides)

    # --- Slide 7 : 6 services ---
    _add_table_slide(
        prs,
        "Les 6 services REST",
        ["#", "Service", "Endpoint", "Rôle"],
        [
            ["1", "Extraction", "POST /api/extract", "PDF → JSON (852 articles)"],
            ["2", "Segmentation", "POST /api/segment", "Articles → chunks"],
            ["3", "Vectorisation", "POST /api/vectorize", "Chunks → embeddings"],
            ["4", "Indexation", "POST /api/index", "Embeddings → ChromaDB"],
            ["5", "Recherche", "POST /api/search", "Question → top-K articles"],
            ["6", "Réponse", "POST /api/chat", "Question → réponse + sources"],
        ],
        notes="Cœur de la conformité ISI. Swagger : localhost:8000/docs. Ingestion 1→4 au démarrage ; requête 5→6 à chaque question.",
        col_widths=[0.45, 1.35, 2.2, 5.1],
    )
    _add_footer(prs.slides[-1], 7, total_slides)

    # --- Slide 8 : Stack ---
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_title_bar(slide, "Stack technique")
    _add_bullets(
        slide,
        [
            "Backend :",
            "   • Python 3.12 + FastAPI + Pydantic",
            "   • PyMuPDF — extraction PDF structurée",
            "   • sentence-transformers (e5-large) — embeddings",
            "   • ChromaDB — base vectorielle persistante",
            "   • Anthropic Claude — génération de réponses",
            "",
            "Frontend :",
            "   • React 19 + Vite · react-markdown · react-pdf / PDF.js",
            "   • Nginx — reverse proxy (/api, /documents)",
            "",
            "DevOps : Docker Compose · healthchecks · PyTorch CPU-only",
        ],
        font_size=15,
    )
    _set_notes(
        slide,
        "e5-large recommandé par le cahier des charges. ChromaDB embarqué sans infra cloud. "
        "PyTorch CPU pour image Docker légère.",
    )
    _add_footer(slide, 8, total_slides)

    # --- Slide 9 : UI ---
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_title_bar(slide, "Interface utilisateur")
    _add_bullets(
        slide,
        [
            "Parcours utilisateur :",
            "   1. Ouvrir http://localhost:8080",
            "   2. Poser une question en français",
            "   3. Lire la réponse structurée (Markdown)",
            "   4. Cliquer sur une source → PDF à la page exacte",
            "   5. Naviguer dans la visionneuse intégrée",
            "",
            "Fonctionnalités : historique session · sources avec score · panneau PDF",
            "Mode dégradé retrieval-only si pas de clé LLM",
            "",
            "⚠ Aide à la consultation — ne remplace pas un avis juridique professionnel",
        ],
        font_size=17,
    )
    _set_notes(slide, "Insister sur la vérifiable : l'utilisateur contrôle la source primaire dans le PDF officiel.")
    _add_footer(slide, 9, total_slides)

    # --- Slide 10 : Démo ---
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_title_bar(slide, "Démonstration live", "http://localhost:8080")
    _add_bullets(
        slide,
        [
            "Préparation : docker compose up -d",
            "",
            "Scénario 1 — Âge du mariage :",
            '   « Quelles sont les conditions d\'âge pour se marier au Sénégal ? »',
            "   → Art. 111 — Sexe et âge (page 22, score ~0,86)",
            "",
            "Scénario 2 — Divorce :",
            '   « Quelles sont les causes du divorce ? »',
            "   → Art. 166 — Causes du divorce",
            "",
            "Scénario 3 — Clic source → visionneuse PDF",
            "Option : Swagger http://localhost:8000/docs (6 endpoints)",
        ],
        font_size=16,
    )
    _set_notes(
        slide,
        "Commenter pendant l'attente : encodage question → ChromaDB → Claude. "
        "Plan B : scripts/chat.py ou captures d'écran.",
    )
    _add_footer(slide, 10, total_slides)

    # --- Slide 11 : Résultats ---
    _add_table_slide(
        prs,
        "Résultats et validation",
        ["Critère", "Résultat"],
        [
            ["Articles / chunks indexés", "852 / 852"],
            ["Dimension embeddings", "1024 (e5-large)"],
            ["Audit conformité", "6/6 endpoints · 12/12 fichiers"],
            ["Tests frontend", "3/3 scénarios OK"],
            ["LLM actif", "claude-sonnet-4-20250514"],
            ["Pertinence — mariage", "Art. 111 (score 0,86)"],
            ["Pertinence — divorce", "Art. 166 (score 0,85)"],
            ["Pertinence — adoption", "Art. 539 (score 0,86)"],
        ],
        notes="Scores cosinus > 0,84 = bonne adéquation sémantique. Proposer test_conformite.py au jury.",
        col_widths=[4.0, 5.1],
    )
    _add_footer(prs.slides[-1], 11, total_slides)

    # --- Slide 12 : Difficultés ---
    _add_table_slide(
        prs,
        "Difficultés rencontrées et solutions",
        ["Difficulté", "Solution retenue"],
        [
            ["Structure PDF complexe", "PyMuPDF + regex Livre/Chapitre/Article"],
            ["ChromaDB Windows/Linux", "Volume Docker nommé chroma_data"],
            ["Visionneuse PDF (worker .mjs)", "Worker PDF.js intégré au bundle JS"],
            ["Port 5173 bloqué (WSL)", "Frontend sur port 8080"],
            ["Build Docker lourd (CUDA)", "PyTorch CPU-only"],
            ["Hallucinations LLM", "Prompt strict + top-K + température 0,2"],
        ],
        notes="Montrer l'itération et la résolution de problèmes d'intégration réels.",
        col_widths=[3.8, 5.3],
    )
    _add_footer(prs.slides[-1], 12, total_slides)

    # --- Slide 13 : Messages clés ---
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_title_bar(slide, "Messages clés")
    _add_bullets(
        slide,
        [
            "1. RAG, pas un chatbot générique — réponses ancrées dans le corpus",
            "2. Traçabilité — chaque réponse cite article, titre et page PDF",
            "3. 6 services REST — architecture modulaire conforme ISI",
            "4. Vérifiable — visionneuse PDF intégrée, pas de boîte noire",
            "5. Déployable — docker compose up -d, reproductible",
            "6. Anti-hallucination — prompt contraint, contexte limité au top-K",
        ],
        font_size=18,
        top=1.7,
    )
    _set_notes(slide, "Répéter ces messages naturellement tout au long de la présentation.")
    _add_footer(slide, 13, total_slides)

    # --- Slide 14 : Conclusion ---
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _add_title_bar(slide, "Conclusion et perspectives")
    _add_bullets(
        slide,
        [
            "Livré :",
            "   ✓ Assistant juridique RAG fonctionnel et déployable",
            "   ✓ 6 services REST + interface chat + visionneuse PDF",
            "   ✓ Documentation complète (README, architecture, présentation)",
            "",
            "Perspectives :",
            "   • Authentification et journalisation",
            "   • Mise à jour automatique du corpus législatif",
            "   • Évaluation RAGAS / benchmarks juridiques",
            "   • Support multilingue (wolof) · déploiement cloud HTTPS",
        ],
        font_size=17,
    )
    _set_notes(slide, "Terminer positivement. Inviter le jury à tester une question en direct.")
    _add_footer(slide, 14, total_slides)

    # --- Slide 15 : Questions ---
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(10), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = COLOR_PRIMARY
    bg.line.fill.background()

    q_box = slide.shapes.add_textbox(Inches(1), Inches(2.2), Inches(8), Inches(2))
    qtf = q_box.text_frame
    qtf.text = "Merci pour votre attention"
    p = qtf.paragraphs[0]
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE
    p.alignment = PP_ALIGN.CENTER

    q2 = qtf.add_paragraph()
    q2.text = "Questions ?"
    q2.font.size = Pt(32)
    q2.font.color.rgb = COLOR_ACCENT
    q2.alignment = PP_ALIGN.CENTER

    contact = slide.shapes.add_textbox(Inches(1), Inches(4.8), Inches(8), Inches(1.5))
    ctf = contact.text_frame
    ctf.text = "Démonstration disponible : http://localhost:8080"
    for line in ["API Swagger : http://localhost:8000/docs", AUTHORS_SHORT]:
        cp = ctf.add_paragraph()
        cp.text = line
    for para in ctf.paragraphs:
        para.font.size = Pt(14)
        para.font.color.rgb = COLOR_WHITE
        para.alignment = PP_ALIGN.CENTER

    _set_notes(
        slide,
        "Inviter le jury à poser une question dans le chatbot ou sur l'architecture RAG.",
    )
    _add_footer(slide, 15, total_slides)

    return prs


def main() -> int:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prs = build_presentation()
    prs.save(str(OUTPUT))
    print(f"Présentation générée : {OUTPUT}")
    print(f"Slides : {len(prs.slides)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
