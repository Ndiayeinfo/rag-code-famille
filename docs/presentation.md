# Document de présentation — RAG Code de la Famille

> **Usage :** support de soutenance orale (slides + notes orateur + scénario de démo)  
> **Durée cible :** 15 à 20 minutes + 5 minutes de démonstration + questions  
> **Public :** Jury ISI — DITI5 / IA Appliquée  
> **Version :** 1.0 — 14 juin 2026

---

## Sommaire

1. [Plan de la présentation](#1-plan-de-la-présentation)
2. [Pitch d'ouverture (30 secondes)](#2-pitch-douverture-30-secondes)
3. [Contenu slide par slide](#3-contenu-slide-par-slide)
4. [Scénario de démonstration live](#4-scénario-de-démonstration-live)
5. [Messages clés à retenir](#5-messages-clés-à-retenir)
6. [Questions anticipées du jury](#6-questions-anticipées-du-jury)
7. [Checklist avant la soutenance](#7-checklist-avant-la-soutenance)
8. [Annexes pour le jury](#8-annexes-pour-le-jury)

---

## 1. Plan de la présentation

| # | Slide | Durée | Objectif |
|---|-------|-------|----------|
| 1 | Titre | 30 s | Accroche et identification |
| 2 | Contexte et problématique | 2 min | Motiver le projet |
| 3 | Objectifs | 1 min 30 | Ce que le système doit accomplir |
| 4 | Solution proposée | 2 min | Vue d'ensemble RAG |
| 5 | Architecture globale | 2 min 30 | Frontend + Backend + données |
| 6 | Les 6 services REST | 3 min | Conformité cahier des charges |
| 7 | Stack technique | 1 min 30 | Choix technologiques |
| 8 | Interface utilisateur | 1 min | Parcours utilisateur |
| 9 | **Démonstration live** | 5 min | Preuve de fonctionnement |
| 10 | Résultats et validation | 2 min | Tests, métriques |
| 11 | Difficultés et solutions | 1 min 30 | Crédibilité technique |
| 12 | Conclusion et perspectives | 1 min | Ouverture |
| 13 | Questions | — | Échanges avec le jury |

**Durée totale estimée :** ~20 min (hors questions)

---

## 2. Pitch d'ouverture (30 secondes)

> *« Bonjour. Nous présentons **RAG Code de la Famille**, un assistant juridique intelligent qui permet à tout citoyen de poser des questions en français sur le Code de la Famille sénégalais et d'obtenir une réponse claire, **sourcée** et **vérifiable** directement dans le PDF officiel. Le système repose sur l'architecture **RAG** — Retrieval-Augmented Generation — et expose **six services REST** conformes au cahier des charges. »*

---

## 3. Contenu slide par slide

---

### Slide 1 — Titre

**À l'écran :**

```
RAG Code de la Famille
Assistant juridique intelligent

Thierno Maadjou SOW
Ahmadou Macka DIALLO
Youssou NDIAYE

DITI5 — IA Appliquée — ISI
Juin 2026
```

**Notes orateur :**
- Se présenter brièvement (nom, filière).
- Annoncer le plan : contexte → solution → architecture → démo → résultats.

---

### Slide 2 — Contexte et problématique

**À l'écran :**

**Le Code de la Famille sénégalais**
- Texte fondateur du droit familial au Sénégal
- **852 articles** répartis en livres, titres et chapitres
- Document PDF dense, difficile à parcourir pour le grand public

**Problèmes identifiés**
- Recherche par mots-clés insuffisante (synonymes, formulations variées)
- Risque d'interprétation erronée sans citation exacte
- Consultation PDF peu ergonomique sur mobile

**Opportunité IA**
- Combiner **recherche sémantique** + **génération de langage** (RAG)
- Garantir la **traçabilité** : chaque réponse renvoie à un article et une page

**Notes orateur :**
- Insister sur le public cible : citoyen, étudiant en droit, professionnel.
- Poser la question : *« Comment trouver rapidement l'article exact qui répond à ma situation ? »*
- Ne pas confondre avec un avocat virtuel : c'est un **outil d'aide à la consultation**.

---

### Slide 3 — Objectifs du projet

**À l'écran :**

| Objectif | Indicateur |
|----------|------------|
| Comprendre une question en langage naturel | Interface chat en français |
| Retrouver les articles pertinents | Top-K avec score de similarité |
| Générer une réponse structurée | Réponse Markdown + citations |
| Permettre la vérification | Lien direct vers la page PDF |
| Respecter le cahier des charges | **6 services REST** indépendants |
| Déployer facilement | Docker Compose en une commande |

**Notes orateur :**
- Distinguer objectifs **fonctionnels** (utilisateur) et **techniques** (architecture modulaire).
- Mentionner la contrainte anti-hallucination : le LLM ne répond qu'à partir des articles retrouvés.

---

### Slide 4 — Solution proposée : le RAG

**À l'écran :**

**Qu'est-ce que le RAG ?**
> Retrieval-Augmented Generation = **Retrouver** puis **Générer**

```mermaid
flowchart LR
    Q[Question] --> R[Recherche<br/>vectorielle]
    R --> C[Articles<br/>pertinents]
    C --> P[Prompt<br/>enrichi]
    P --> L[LLM Claude]
    L --> REP[Réponse<br/>sourcée]
```

**Deux phases**
1. **Offline** — Ingestion : PDF → extraction → chunks → embeddings → ChromaDB
2. **Online** — Requête : question → recherche → prompt → réponse LLM

**Chiffres clés**
- 852 articles indexés
- Modèle d'embedding : `multilingual-e5-large` (1024 dimensions)
- LLM : Claude Sonnet 4

**Notes orateur :**
- Expliquer simplement : *« On ne demande pas au LLM de connaître la loi par cœur — on lui fournit les bons articles au moment de la question. »*
- C'est la différence entre un chatbot générique et un RAG domain-specific.

---

### Slide 5 — Architecture globale

**À l'écran :**

```mermaid
flowchart TB
    U[Utilisateur] --> FE[Frontend React<br/>:8080]
    FE -->|/api/chat| BE[Backend FastAPI<br/>:8000]
    FE -->|/documents/| BE
    BE --> CHROMA[(ChromaDB<br/>852 vecteurs)]
    BE --> LLM[API Claude]
    BE --> PDF[CODE-DE-LA-FAMILLE.pdf]
```

**Deux conteneurs Docker**
| Composant | Rôle |
|-----------|------|
| **rag-frontend** | Interface chat + visionneuse PDF + proxy Nginx |
| **rag-backend** | Pipeline RAG, API REST, index vectoriel |

**Notes orateur :**
- Montrer le schéma du document d'architecture si le jury veut plus de détail.
- Insister sur la **séparation des responsabilités** : UI ≠ logique métier ≠ stockage.

---

### Slide 6 — Les 6 services REST

**À l'écran :**

| # | Service | Endpoint | Rôle |
|---|---------|----------|------|
| 1 | **Extraction** | `POST /api/extract` | PDF → JSON (852 articles) |
| 2 | **Segmentation** | `POST /api/segment` | Articles → chunks |
| 3 | **Vectorisation** | `POST /api/vectorize` | Chunks → embeddings |
| 4 | **Indexation** | `POST /api/index` | Embeddings → ChromaDB |
| 5 | **Recherche** | `POST /api/search` | Question → top-K articles |
| 6 | **Réponse** | `POST /api/chat` | Question → réponse + sources |

**Pipeline d'ingestion (services 1→4)** → exécuté au démarrage Docker  
**Pipeline de requête (services 5→6)** → exécuté à chaque question

**Notes orateur :**
- C'est le cœur de la conformité au cahier des charges ISI.
- Chaque service est un **module Python indépendant** (`src/extraction/`, `src/segmentation/`, …).
- Swagger disponible sur `http://localhost:8000/docs` pour démontrer les contrats API.

---

### Slide 7 — Stack technique

**À l'écran :**

**Backend**
| Technologie | Usage |
|-------------|-------|
| Python 3.12 + FastAPI | API REST, validation Pydantic |
| PyMuPDF | Extraction structurée du PDF |
| sentence-transformers | Embeddings multilingues (e5-large) |
| ChromaDB | Base vectorielle persistante |
| Anthropic Claude | Génération de réponses |

**Frontend**
| Technologie | Usage |
|-------------|-------|
| React 19 + Vite | Interface utilisateur |
| react-markdown | Rendu des réponses |
| react-pdf / PDF.js | Visionneuse intégrée |
| Nginx | Reverse proxy en production |

**DevOps**
- Docker Compose, healthchecks, volumes persistants

**Notes orateur :**
- Justifier **e5-large** : recommandé par le cahier des charges, excellent en français.
- Justifier **ChromaDB** : embarqué, pas d'infrastructure externe, idéal pour un prototype robuste.
- PyTorch **CPU-only** dans Docker : image plus légère, pas de GPU requis.

---

### Slide 8 — Interface utilisateur

**À l'écran :**

**Parcours utilisateur**
1. Ouvrir `http://localhost:8080`
2. Poser une question en français
3. Lire la réponse structurée (Markdown)
4. Cliquer sur une **source** → PDF s'ouvre à la **page exacte**
5. Naviguer page par page dans la visionneuse

**Fonctionnalités**
- Historique de conversation (session)
- Sources cliquables avec score de pertinence
- Panneau PDF latéral (desktop) ou empilé (mobile)
- Mode dégradé **retrieval-only** si pas de clé LLM

**Notes orateur :**
- Insister sur la **vérifiabilité** : l'utilisateur peut toujours contrôler la source primaire.
- Mentionner le disclaimer : aide à la consultation, pas un avis juridique.

---

### Slide 9 — Démonstration live

**→ Voir [section 4](#4-scénario-de-démonstration-live) pour le script détaillé.**

**À l'écran (pendant la démo) :**
- Capture d'écran ou navigateur en plein écran
- URL : **http://localhost:8080**

**Notes orateur :**
- Annoncer : *« Je vais maintenant montrer le système en conditions réelles. »*
- Préparer Docker avant la soutenance (`docker compose up -d`).

---

### Slide 10 — Résultats et validation

**À l'écran :**

**Données indexées**
| Métrique | Valeur |
|----------|--------|
| Articles extraits | 852 |
| Chunks indexés | 852 |
| Dimension embeddings | 1024 |
| Collection ChromaDB | `code_famille_senegal` |

**Tests automatisés**

| Test | Résultat |
|------|----------|
| Audit conformité (`test_conformite.py`) | 6/6 endpoints, 12/12 fichiers |
| Tests frontend (`test_frontend.py`) | 3/3 scénarios OK |
| Modèle LLM actif | `claude:claude-sonnet-4-20250514` |

**Exemples de pertinence**

| Question | Article retrouvé (top-1) | Score |
|----------|--------------------------|-------|
| Conditions d'âge pour se marier | Art. 111 — Sexe et âge | 0,86 |
| Causes du divorce | Art. 166 — Causes du divorce | 0,85 |
| Adoption plénière | Art. 539 — Adoption plénière | 0,86 |

**Notes orateur :**
- Les scores cosinus élevés (> 0,84) montrent une bonne adéquation sémantique.
- Proposer d'exécuter `test_conformite.py` si le jury le souhaite.

---

### Slide 11 — Difficultés rencontrées et solutions

**À l'écran :**

| Difficulté | Solution retenue |
|------------|------------------|
| Extraction PDF (structure complexe) | Regex + PyMuPDF, détection Livre/Chapitre/Article |
| Incompatibilité ChromaDB Windows/Linux | Volume Docker nommé (`chroma_data`) |
| Visionneuse PDF (worker `.mjs`) | Worker PDF.js intégré au bundle JavaScript |
| Port 5173 bloqué sous Windows (WSL) | Frontend exposé sur le port **8080** |
| Temps de build Docker (PyTorch CUDA) | PyTorch CPU-only, timeout pip 300 s |
| Hallucinations LLM | Prompt strict + contexte limité au top-K |

**Notes orateur :**
- Montrer qu'on a **itéré** et résolu des vrais problèmes d'intégration.
- Ne pas s'attarder : 1 phrase par ligne suffit.

---

### Slide 12 — Conclusion et perspectives

**À l'écran :**

**Ce que nous avons livré**
- Assistant juridique RAG **fonctionnel** et **déployable**
- **6 services REST** conformes au cahier des charges
- Interface web avec **chat**, **citations** et **visionneuse PDF**
- Documentation complète (README, architecture, présentation)

**Perspectives d'évolution**
- Authentification et journalisation des consultations
- Mise à jour automatique du corpus législatif
- Évaluation quantitative (RAGAS, benchmarks juridiques)
- Support multilingue (wolof)
- Déploiement cloud (HTTPS, scaling horizontal)

**Remerciements**

> *« Merci pour votre attention. Nous sommes disponibles pour la démonstration et vos questions. »*

**Notes orateur :**
- Terminer sur une note positive et ouverte.
- Inviter le jury à poser une question en direct dans le chatbot.

---

## 4. Scénario de démonstration live

### Préparation (avant la soutenance)

```powershell
cd rag-code-famille
docker compose up -d
docker compose ps          # rag-backend = healthy, rag-frontend = Up
```

Ouvrir dans le navigateur : **http://localhost:8080**  
Vérifier une question test 5 minutes avant.

### Déroulé recommandé (5 minutes)

#### Étape 1 — Interface (30 s)

- Montrer la page d'accueil et le message de bienvenue.
- Dire : *« L'utilisateur pose sa question en langage naturel, sans connaître les numéros d'articles. »*

#### Étape 2 — Question sur le mariage (2 min)

**Question à saisir :**
> *« Quelles sont les conditions d'âge pour se marier au Sénégal ? »*

**À commenter pendant l'attente (~5–10 s) :**
- La question part vers `/api/chat`
- Le backend encode la question, interroge ChromaDB, envoie le contexte à Claude

**À montrer dans la réponse :**
- Texte structuré en français
- Citation de l'**article 111** (Sexe et âge)
- Liste des **sources** avec score (~0,86)

#### Étape 3 — Visionneuse PDF (1 min 30)

- Cliquer sur la source **Art. 111**
- Le panneau PDF s'ouvre à la **page 22**
- Naviguer (‹ ›) pour montrer la navigation
- Dire : *« L'utilisateur vérifie directement le texte officiel — transparence totale. »*

#### Étape 4 — Deuxième question (1 min)

**Question :**
> *« Quelles sont les causes du divorce ? »*

- Montrer que le système retrouve l'**Art. 166**
- Réponse différente, sources mises à jour

#### Étape 5 — Swagger (optionnel, 30 s)

- Ouvrir `http://localhost:8000/docs`
- Montrer rapidement les **6 endpoints**
- Retourner au frontend

### Plan B (si la démo échoue)

1. Montrer une **capture d'écran** ou une **vidéo** pré-enregistrée.
2. Exécuter en CLI :
   ```powershell
   .\.venv\Scripts\python.exe scripts\chat.py "Quel est l'âge minimum pour se marier ?"
   ```
3. Montrer les logs Docker :
   ```powershell
   docker compose logs backend --tail 20
   ```

---

## 5. Messages clés à retenir

À répéter naturellement pendant la présentation :

1. **RAG, pas un chatbot générique** — les réponses s'appuient sur le corpus indexé.
2. **Traçabilité** — chaque réponse cite des articles avec numéro et page PDF.
3. **6 services REST** — architecture modulaire conforme au cahier des charges.
4. **Vérifiable** — visionneuse PDF intégrée, pas de « boîte noire ».
5. **Déployable** — `docker compose up -d`, reproductible sur toute machine.
6. **Anti-hallucination** — prompt contraint, température basse (0,2), top-K limité.

---

## 6. Questions anticipées du jury

> **Document complet :** voir [faq-jury.md](faq-jury.md) — **80+ questions/réponses** (technique, architecture, juridique, éthique, pièges).

### Questions techniques

**Q : Qu'est-ce que le RAG et pourquoi ne pas utiliser le LLM seul ?**  
> Le LLM seul peut inventer des articles. Le RAG retrouve d'abord les passages pertinents dans ChromaDB, puis le LLM reformule **uniquement** à partir de ce contexte. C'est la garantie de fidélité documentaire.

**Q : Pourquoi ChromaDB et pas Pinecone ou FAISS ?**  
> ChromaDB est embarqué, persistant, sans infrastructure cloud. Idéal pour un déploiement local reproductible. Pinecone serait pertinent en production à grande échelle.

**Q : Pourquoi le modèle e5-large ?**  
> Recommandé par le cahier des charges, optimisé pour le multilingue et le français. Préfixes `query:` / `passage:` pour séparer questions et documents. 1024 dimensions, bon compromis qualité / performance.

**Q : Comment gérez-vous les hallucinations ?**  
> Trois niveaux : (1) contexte limité au top-K articles retrouvés, (2) prompt système interdisant l'invention, (3) température 0,2. L'utilisateur peut toujours vérifier dans le PDF.

**Q : Que se passe-t-il sans clé API Claude ?**  
> Mode **retrieval-only** : le système affiche les articles trouvés sans reformulation LLM. Le chatbot reste fonctionnel.

**Q : Combien de temps prend une requête ?**  
> Recherche vectorielle : < 1 s. Génération Claude : 5–15 s selon la question. Premier démarrage Docker : 10–20 min (téléchargement modèle + indexation).

### Questions architecture

**Q : Pourquoi séparer frontend et backend ?**  
> Découplage UI / API, proxy Nginx unique pour l'utilisateur, possibilité de tester l'API indépendamment (Swagger, scripts CLI).

**Q : Comment fonctionne l'extraction PDF ?**  
> PyMuPDF lit le PDF page par page, des regex détectent les marqueurs `Article N`, `LIVRE`, `CHAPITRE`, et structurent titre + corps + métadonnées (page, livre).

**Q : Les 852 chunks correspondent-ils aux 852 articles ?**  
> Oui, dans notre corpus chaque article forme un chunk (articles suffisamment courts). La segmentation decoupe les articles longs avec overlap de 80 tokens.

### Questions métier / éthique

**Q : Est-ce un conseil juridique ?**  
> Non. C'est un outil d'**aide à la consultation** du texte legal. Le disclaimer est affiché. Seul un professionnel du droit peut conseiller.

**Q : Le corpus est-il à jour ?**  
> Le système indexe le PDF fourni (`CODE-DE-LA-FAMILLE.pdf`). Une mise à jour nécessite une ré-ingestion (`FORCE_REINGEST=1`).

**Q : Peut-on étendre à d'autres codes (travail, pénal) ?**  
> Oui, l'architecture est générique : remplacer le PDF, relancer l'ingestion. Seul l'extracteur pourrait nécessiter des ajustements selon la structure du document.

---

## 7. Checklist avant la soutenance

### La veille

- [ ] `docker compose up -d` — conteneurs **healthy**
- [ ] Tester http://localhost:8080 — chat + PDF OK
- [ ] `.env` configuré avec `ANTHROPIC_API_KEY` valide
- [ ] `python scripts/test_frontend.py` → 3/3 OK
- [ ] `python scripts/test_conformite.py` → 6/6 endpoints OK
- [ ] Préparer captures d'écran de secours
- [ ] Charger laptop sur secteur

### 30 minutes avant

- [ ] Relancer Docker si nécessaire : `docker compose restart`
- [ ] Onglet http://localhost:8080 ouvert
- [ ] Onglet http://localhost:8000/docs ouvert (optionnel)
- [ ] Désactiver notifications Windows
- [ ] Tester une question rapide

### Matériel à prévoir

- [ ] PC + adaptateur HDMI / VGA
- [ ] Connexion Internet (API Claude)
- [ ] Clé USB avec projet + captures de secours
- [ ] Ce document imprimé ou sur second écran

---

## 8. Annexes pour le jury

### Liens utiles (runtime)

| Ressource | URL |
|-----------|-----|
| Interface chat | http://localhost:8080 |
| API Swagger | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |
| PDF source | http://localhost:8080/documents/CODE-DE-LA-FAMILLE.pdf |

### Documentation projet

| Document | Chemin |
|----------|--------|
| Guide d'installation | [README.md](../README.md) |
| Architecture détaillée | [docs/architecture.md](architecture.md) |
| Présentation (notes orateur) | [docs/presentation.md](presentation.md) |
| **PowerPoint de soutenance** | [docs/presentation.pptx](presentation.pptx) |
| **FAQ jury (Q&R)** | [docs/faq-jury.md](faq-jury.md) |
| **Glossaire technique** | [docs/glossaire.md](glossaire.md) |

### Commandes de démonstration rapide

```powershell
# État des services
docker compose ps

# Test chat en CLI
.\.venv\Scripts\python.exe scripts\chat.py "Quel est l'âge minimum pour se marier ?"

# Audit conformité
.\.venv\Scripts\python.exe scripts\test_conformite.py

# Logs backend en direct
docker compose logs -f backend
```

### Structure suggérée pour vos slides PowerPoint / Canva

Si vous convertissez ce document en slides visuelles :

1. **1 slide = 1 idée** — maximum 6 bullet points par slide
2. **Schémas** — reprendre les diagrammes Mermaid de `architecture.md`
3. **Captures d'écran** — interface chat, visionneuse PDF, Swagger
4. **Police** — sans-serif (DM Sans, Arial), titre ≥ 28 pt, corps ≥ 18 pt
5. **Couleurs** — reprendre la palette du frontend (tons sobres, juridique)
6. **Slide démo** — une seule slide « Démo live » puis basculer sur le navigateur

---

*Bon courage pour votre soutenance !*
