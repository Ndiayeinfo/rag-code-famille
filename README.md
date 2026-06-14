# RAG Code de la Famille — Assistant juridique sénégalais

Chatbot **RAG** (Retrieval-Augmented Generation) expert en **Code de la Famille sénégalais**.  
Le système extrait et indexe le PDF officiel, répond aux questions juridiques en français avec citations d'articles, et affiche le document source dans une visionneuse PDF intégrée.

---

## Table des matières

1. [Vue d'ensemble](#1-vue-densemble)
2. [Architecture](#2-architecture)
3. [Prérequis](#3-prérequis)
4. [Démarrage rapide (Docker)](#4-démarrage-rapide-docker)
5. [Installation locale (développement)](#5-installation-locale-développement)
6. [Configuration](#6-configuration)
7. [Structure du projet](#7-structure-du-projet)
8. [Pipeline RAG — Les 6 services](#8-pipeline-rag--les-6-services)
9. [API REST](#9-api-rest)
10. [Interface web](#10-interface-web)
11. [Scripts utilitaires](#11-scripts-utilitaires)
12. [Tests et validation](#12-tests-et-validation)
13. [Déploiement Docker (détails)](#13-déploiement-docker-détails)
14. [Dépannage](#14-dépannage)
15. [Conformité cahier des charges](#15-conformité-cahier-des-charges)
16. [Technologies utilisées](#16-technologies-utilisées)

---

## 1. Vue d'ensemble

### Objectif

Permettre à tout utilisateur de poser des questions en langage naturel sur le droit de la famille au Sénégal et d'obtenir :

- une **réponse structurée en français**, générée par un LLM (Claude ou OpenAI) ;
- des **citations d'articles** avec numéro, titre et page ;
- un **lien cliquable** vers la page exacte du PDF source.

### Données indexées

| Élément | Valeur |
|---------|--------|
| Document source | `CODE-DE-LA-FAMILLE.pdf` |
| Articles extraits | **852** |
| Chunks vectorisés | **852** |
| Modèle d'embedding | `intfloat/multilingual-e5-large` (1024 dimensions) |
| Base vectorielle | ChromaDB (collection `code_famille_senegal`) |
| LLM par défaut | Claude Sonnet 4 (`claude-sonnet-4-20250514`) |

### URLs en production Docker

| Service | URL |
|---------|-----|
| **Interface chat** | http://localhost:8080 |
| **API backend** | http://localhost:8000 |
| **Documentation Swagger** | http://localhost:8000/docs |
| **PDF source** | http://localhost:8080/documents/CODE-DE-LA-FAMILLE.pdf |

> **Note Windows :** le frontend est exposé sur le port **8080** (et non 5173) pour éviter un conflit avec le relais WSL (`wslrelay`) qui bloque `localhost` en IPv6.

---

## 2. Architecture

> **Documentation détaillée :** voir [docs/architecture.md](docs/architecture.md) (arc42, modèle C4, ADR, vues d'exécution et de déploiement).  
> **Support de soutenance :** voir [docs/presentation.md](docs/presentation.md) (slides, notes orateur, scénario de démo).  
> **PowerPoint :** [docs/presentation.pptx](docs/presentation.pptx) — régénérer avec `python scripts/generate_presentation.py`.  
> **Questions jury (FAQ) :** [docs/faq-jury.md](docs/faq-jury.md) — 80+ questions/réponses anticipées.  
> **Glossaire technique :** [docs/glossaire.md](docs/glossaire.md) — définitions des termes du projet.

```mermaid
flowchart TB
    subgraph Frontend["Frontend (React + Nginx :8080)"]
        UI[Interface chat]
        PDF[Visionneuse PDF.js]
    end

    subgraph Backend["Backend (FastAPI :8000)"]
        S1[1. Extraction]
        S2[2. Segmentation]
        S3[3. Vectorisation]
        S4[4. Indexation]
        S5[5. Recherche]
        S6[6. Réponse LLM]
    end

    subgraph Stockage
        JSON[(articles.json / chunks.json)]
        CHROMA[(ChromaDB)]
        HF[(Cache HuggingFace)]
    end

    PDF_SRC[CODE-DE-LA-FAMILLE.pdf]

    UI -->|POST /api/chat| S6
    S6 --> S5
    S5 --> CHROMA
    S5 --> S3
    S1 --> JSON
    S2 --> JSON
    S3 --> S4
    S4 --> CHROMA
    S3 --> HF
    PDF_SRC --> S1
    PDF -->|GET /documents/*.pdf| PDF_SRC
```

### Flux d'une question utilisateur

1. L'utilisateur saisit une question dans l'interface React.
2. Le frontend envoie `POST /api/chat` via le proxy Nginx.
3. Le **Service 5 (Recherche)** encode la question et interroge ChromaDB (top-K articles).
4. Le **Service 6 (Réponse)** formate le contexte et appelle Claude/OpenAI.
5. La réponse JSON (texte + sources) est affichée en Markdown ; un clic sur une source ouvre le PDF à la bonne page.

---

## 3. Prérequis

### Pour Docker (recommandé)

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) 4.x ou supérieur
- 8 Go RAM minimum (16 Go recommandé pour le premier démarrage)
- Connexion Internet (téléchargement du modèle d'embedding ~2 Go au premier lancement)

### Pour le développement local

- Python **3.12+**
- Node.js **22+** et npm
- Git

### Clés API (optionnelles mais recommandées)

| Variable | Usage | Obtention |
|----------|-------|-----------|
| `ANTHROPIC_API_KEY` | Génération de réponses Claude | https://console.anthropic.com/settings/keys |
| `OPENAI_API_KEY` | Alternative OpenAI | https://platform.openai.com/api-keys |
| `HF_TOKEN` | Accélère le téléchargement HuggingFace | https://huggingface.co/settings/tokens |

Sans clé LLM, le système fonctionne en mode **retrieval-only** (extrait les articles trouvés sans reformulation par IA).

---

## 4. Démarrage rapide (Docker)

### 1. Cloner et configurer

```powershell
cd rag-code-famille
copy .env.example .env
# Éditez .env et ajoutez ANTHROPIC_API_KEY=sk-ant-...
```

### 2. Lancer la stack

```powershell
docker compose up -d
```

Au **premier démarrage**, le backend :
1. Extrait le PDF → `data/processed/articles.json`
2. Vectorise et indexe les 852 chunks dans ChromaDB (~10–20 min selon la machine)
3. Démarre l'API FastAPI

Aux démarrages suivants, l'index existant est réutilisé (pas de ré-ingestion).

### 3. Suivre les logs

```powershell
docker compose logs -f backend
```

Messages attendus :
```
-> Index ChromaDB existant detecte, ingestion ignoree.
-> Demarrage de l'API...
INFO: Uvicorn running on http://0.0.0.0:8000
```

### 4. Ouvrir l'application

**http://localhost:8080**

### Commandes utiles

```powershell
docker compose ps                  # État des conteneurs
docker compose logs -f backend     # Logs backend
docker compose logs -f frontend    # Logs frontend
docker compose down                # Arrêter
docker compose down -v             # Arrêter + supprimer volumes (ré-indexation au prochain up)
docker compose build --no-cache    # Reconstruire les images
```

---

## 5. Installation locale (développement)

### Backend

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
copy .env.example .env
# Configurer .env
```

#### Pipeline d'ingestion manuel

```powershell
# 1. Extraire le PDF
python scripts/extract.py

# 2. Segmenter + vectoriser + indexer
python scripts/ingest.py --reset

# 3. Démarrer l'API
uvicorn src.api.main:app --reload --host 127.0.0.1 --port 8000
```

> **Attention :** ne lancez pas `uvicorn` en local si Docker écoute déjà sur le port 8000.

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Le serveur Vite démarre sur http://localhost:5173 avec proxy vers l'API (`/api` → `:8000`).

---

## 6. Configuration

Copiez `.env.example` vers `.env` à la racine du projet.

```env
# HuggingFace (optionnel)
HF_TOKEN=

# LLM — Claude (recommandé)
ANTHROPIC_API_KEY=sk-ant-...
LLM_PROVIDER=claude
LLM_MODEL=claude-sonnet-4-20250514

# LLM — OpenAI (alternative)
# OPENAI_API_KEY=sk-...
# LLM_PROVIDER=openai
# LLM_MODEL=gpt-4o-mini

# Embedding (ne pas changer après indexation sans ré-ingérer)
EMBEDDING_MODEL=intfloat/multilingual-e5-large
```

### Variables Docker (docker-compose.yml)

| Variable | Valeur | Description |
|----------|--------|-------------|
| `EMBEDDING_MODEL` | `intfloat/multilingual-e5-large` | Modèle sentence-transformers |
| `HF_HOME` | `/app/data/huggingface` | Cache modèles HuggingFace (volume Docker) |
| `FORCE_REINGEST` | `"0"` | `"1"` pour forcer une ré-indexation complète |

### Paramètres internes (`src/config.py`)

| Paramètre | Valeur | Description |
|-----------|--------|-------------|
| `MAX_CHUNK_TOKENS` | 500 | Taille max d'un chunk |
| `OVERLAP_TOKENS` | 80 | Chevauchement entre chunks |
| `TOP_K_DEFAULT` | 4 | Nombre d'articles retournés par défaut |
| `COLLECTION_NAME` | `code_famille_senegal` | Nom de la collection ChromaDB |

---

## 7. Structure du projet

```
rag-code-famille/
├── CODE-DE-LA-FAMILLE.pdf      # Document source officiel
├── Dockerfile                   # Image backend Python
├── docker-compose.yml           # Orchestration backend + frontend
├── requirements.txt             # Dépendances Python
├── .env.example                 # Modèle de configuration
│
├── src/                         # Code source backend
│   ├── api/
│   │   ├── main.py              # Point d'entrée FastAPI (6 endpoints)
│   │   └── schemas.py           # Modèles Pydantic request/response
│   ├── config.py                # Configuration centralisée
│   ├── rag.py                   # Singletons des services RAG
│   ├── extraction/              # Service 1 — PDF → JSON
│   ├── segmentation/            # Service 2 — Articles → chunks
│   ├── vectorisation/           # Service 3 — Embeddings e5
│   ├── indexation/              # Service 4 — ChromaDB
│   ├── recherche/               # Service 5 — Recherche sémantique
│   └── reponse/                 # Service 6 — LLM + prompts
│       ├── service.py
│       ├── llm.py
│       └── prompts.py
│
├── scripts/
│   ├── extract.py               # Extraction CLI
│   ├── ingest.py                # Pipeline complet d'ingestion
│   ├── search.py                # Test recherche CLI
│   ├── chat.py                  # Test chat CLI
│   ├── test_conformite.py       # Audit cahier des charges
│   ├── test_frontend.py         # Tests intégration frontend
│   ├── docker-entrypoint.sh     # Démarrage automatique Docker
│   └── docker-deploy.py         # Helper déploiement
│
├── frontend/                    # Interface React
│   ├── Dockerfile
│   ├── nginx.conf               # Reverse proxy API + PDF
│   ├── src/
│   │   ├── App.jsx              # Layout chat + visionneuse PDF
│   │   ├── pdfSetup.js          # Initialisation worker PDF.js
│   │   ├── api/chat.js          # Client API
│   │   └── components/
│   │       ├── ChatPanel.jsx
│   │       └── PdfViewer.jsx
│   └── public/
│
└── data/
    ├── processed/
    │   ├── articles.json        # 852 articles extraits
    │   └── chunks.json          # Chunks segmentés
    └── chroma/                  # Index ChromaDB (volume Docker en prod)
```

---

## 8. Pipeline RAG — Les 6 services

### Service 1 — Extraction (`src/extraction/service.py`)

- **Entrée :** PDF du Code de la Famille
- **Sortie :** JSON structuré (`articles.json`)
- **Technologie :** PyMuPDF (`fitz`)
- **Logique :** détection des marqueurs `Article N`, `LIVRE`, `CHAPITRE`, extraction du titre et du corps, métadonnées (page, livre, chapitre)

### Service 2 — Segmentation (`src/segmentation/service.py`)

- **Entrée :** liste d'articles JSON
- **Sortie :** chunks (`chunks.json`)
- **Paramètres :** max 500 tokens, overlap 80 tokens
- **Logique :** découpe des articles longs en fragments chevauchants, préservation des métadonnées

### Service 3 — Vectorisation (`src/vectorisation/service.py`)

- **Entrée :** chunks textuels
- **Sortie :** chunks enrichis avec vecteurs (1024 dim)
- **Modèle :** `intfloat/multilingual-e5-large` via `sentence-transformers`
- **Préfixe E5 :** `passage:` pour les documents, `query:` pour les questions

### Service 4 — Indexation (`src/indexation/service.py`)

- **Entrée :** chunks vectorisés
- **Sortie :** collection ChromaDB persistante
- **Métriques :** similarité cosinus (HNSW)
- **Métadonnées stockées :** `id_article`, `titre_article`, `page`, `livre`, `chapitre`

### Service 5 — Recherche (`src/recherche/service.py`)

- **Entrée :** question utilisateur + `top_k`
- **Sortie :** liste d'articles triés par score de pertinence
- **Score :** `1 - distance_cosinus` (0 à 1)

### Service 6 — Réponse LLM (`src/reponse/service.py`)

- **Entrée :** question + articles retrouvés
- **Sortie :** réponse Markdown + sources cliquables
- **LLM :** Claude (prioritaire) ou OpenAI, température 0.2
- **Fallback :** mode `retrieval-only` si aucune clé API
- **Contraintes prompt :** pas d'hallucination, citations obligatoires, réponse en français

---

## 9. API REST

Documentation interactive : **http://localhost:8000/docs**

### Endpoints

| # | Méthode | Route | Description |
|---|---------|-------|-------------|
| — | GET | `/health` | Santé de l'API |
| 1 | POST | `/api/extract` | PDF → articles JSON |
| 2 | POST | `/api/segment` | Articles → chunks |
| 3 | POST | `/api/vectorize` | Chunks → embeddings |
| 4 | POST | `/api/index` | Embeddings → ChromaDB |
| 5 | POST | `/api/search` | Question → articles pertinents |
| 6 | POST | `/api/chat` | Question → réponse + sources |

### Exemples

#### Recherche sémantique

```bash
curl -X POST http://localhost:8000/api/search \
  -H "Content-Type: application/json" \
  -d "{\"question\": \"Quel est l age minimum pour se marier ?\", \"top_k\": 3}"
```

**Réponse :**
```json
{
  "question": "Quel est l age minimum pour se marier ?",
  "resultats": [
    {
      "score": 0.8643,
      "id_article": "111",
      "titre": "Sexe et âge",
      "texte": "...",
      "page": 22,
      "livre": "LIVRE PREMIER",
      "chapitre": "CHAPITRE II"
    }
  ]
}
```

#### Chat juridique

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d "{\"question\": \"Quelles sont les causes du divorce ?\", \"top_k\": 4}"
```

**Réponse :**
```json
{
  "question": "Quelles sont les causes du divorce ?",
  "reponse": "Selon le Code de la Famille sénégalais...",
  "sources": [
    {
      "id_article": "166",
      "titre": "Causes du divorce",
      "page": 30,
      "score": 0.848,
      "livre": "LIVRE PREMIER",
      "lien_pdf": "/documents/CODE-DE-LA-FAMILLE.pdf#page=30"
    }
  ],
  "modele": "claude:claude-sonnet-4-20250514"
}
```

#### Extraction PDF (upload)

```bash
curl -X POST http://localhost:8000/api/extract \
  -F "pdf=@CODE-DE-LA-FAMILLE.pdf"
```

Sans fichier uploadé, l'endpoint utilise le PDF présent à la racine du projet.

---

## 10. Interface web

### Fonctionnalités

- **Chat conversationnel** avec historique de session (`sessionStorage`)
- **Réponses Markdown** (gras, listes, citations)
- **Sources cliquables** — ouvrent la visionneuse PDF à la page exacte
- **Navigation PDF** — page précédente / suivante, fermeture du panneau
- **Design responsive** — panneau PDF latéral sur grand écran, empilé sur mobile

### Stack frontend

| Composant | Technologie |
|-----------|-------------|
| Framework | React 19 + Vite 6 |
| Markdown | react-markdown |
| PDF | react-pdf + PDF.js (worker intégré au bundle) |
| Serveur prod | Nginx Alpine (proxy `/api/` et `/documents/`) |

### Proxy Nginx

Le frontend Docker sert les fichiers statiques et proxifie :
- `/api/*` → `backend:8000/api/*`
- `/documents/*` → `backend:8000/documents/*`
- `/health` → `backend:8000/health`

---

## 11. Scripts utilitaires

| Script | Commande | Description |
|--------|----------|-------------|
| Extraction | `python scripts/extract.py` | PDF → `data/processed/articles.json` |
| Ingestion | `python scripts/ingest.py --reset` | Pipeline complet (segment → vectorise → index) |
| Recherche CLI | `python scripts/search.py "votre question"` | Test recherche sans LLM |
| Chat CLI | `python scripts/chat.py "votre question"` | Test chat complet |
| Conformité | `python scripts/test_conformite.py` | Audit 6 endpoints + fichiers requis |
| Frontend | `python scripts/test_frontend.py` | Tests intégration via proxy (port 8080) |
| Déploiement | `python scripts/docker-deploy.py` | Vérification post-déploiement Docker |

---

## 12. Tests et validation

### Audit de conformité (cahier des charges ISI)

```powershell
.\.venv\Scripts\python.exe scripts\test_conformite.py
```

Vérifie :
- présence des 12 fichiers requis ;
- disponibilité des 6 endpoints REST (`/openapi.json`) ;
- API backend accessible.

### Tests frontend (chat + PDF)

```powershell
docker compose up -d
.\.venv\Scripts\python.exe scripts\test_frontend.py
```

3 scénarios testés :
1. Conditions d'âge pour le mariage → Art. 111
2. Causes du divorce → Art. 166
3. Adoption plénière → Art. 539

### Tests manuels recommandés

1. Ouvrir http://localhost:8080
2. Poser : *« Quel est l'âge minimum pour se marier au Sénégal ? »*
3. Vérifier la réponse avec citation Art. 111
4. Cliquer sur la source → le PDF s'ouvre à la page 22
5. Vérifier http://localhost:8000/docs (Swagger)

---

## 13. Déploiement Docker (détails)

### Services

| Conteneur | Image | Port hôte | Rôle |
|-----------|-------|-----------|------|
| `rag-backend` | `rag-code-famille-backend` | 8000 | API FastAPI + pipeline RAG |
| `rag-frontend` | `rag-code-famille-frontend` | 8080 | Nginx + React build |

### Volumes

| Volume | Contenu |
|--------|---------|
| `chroma_data` | Index ChromaDB persistant |
| `hf_cache` | Modèles HuggingFace téléchargés |
| `./data/processed` (bind) | `articles.json`, `chunks.json` |
| `./CODE-DE-LA-FAMILLE.pdf` (bind, ro) | PDF source |

### Entrypoint backend (`scripts/docker-entrypoint.sh`)

1. Extrait le PDF si `articles.json` absent
2. Vérifie si ChromaDB contient des documents
3. Lance `ingest.py --reset` uniquement si index vide ou `FORCE_REINGEST=1`
4. Démarre `uvicorn` sur `0.0.0.0:8000`

### Healthcheck

- **Backend :** `GET /health` toutes les 30 s (période de grâce 20 min au 1er démarrage)
- **Frontend :** dépend de `backend: service_healthy`

### Image backend

- Base : `python:3.12-slim`
- PyTorch **CPU only** (évite ~2 Go de dépendances CUDA)
- Timeout pip : 300 s, 5 retries

---

## 14. Dépannage

### Le frontend n'est pas accessible

| Symptôme | Cause | Solution |
|----------|-------|----------|
| Timeout sur `localhost:5173` | Conflit WSL/Docker sur le port 5173 | Utiliser **http://localhost:8080** |
| Page blanche | Cache navigateur | Ctrl+F5 (rechargement forcé) |
| 502 Bad Gateway | Backend pas encore prêt | Attendre la fin de l'ingestion (`docker compose logs -f backend`) |

### Erreur PDF.js / visionneuse

| Symptôme | Solution |
|----------|----------|
| `Setting up fake worker failed` | Reconstruire le frontend : `docker compose build frontend && docker compose up -d frontend` |
| PDF ne s'affiche pas | Vérifier http://localhost:8080/documents/CODE-DE-LA-FAMILLE.pdf |

Le worker PDF.js est intégré au bundle JavaScript (`src/pdfSetup.js`) pour éviter les problèmes de chargement de fichiers `.mjs` par Nginx.

### API renvoie 503

| Cause | Solution |
|-------|----------|
| ChromaDB vide ou corrompu | `docker compose down -v && docker compose up -d` (ré-indexation) |
| Modèle embedding non chargé | Attendre le premier démarrage ou vérifier les logs |
| Erreur LLM (`Connection error`) | Vérifier `ANTHROPIC_API_KEY` dans `.env`, redémarrer : `docker compose restart backend` |

### Mode `retrieval-only` au lieu de Claude

- La clé `ANTHROPIC_API_KEY` est absente ou invalide dans `.env`
- Redémarrer le backend après modification : `docker compose restart backend`

### Conflit de port 8000

- Ne pas lancer `uvicorn` en local si Docker utilise le port 8000
- Vérifier les processus : `netstat -ano | findstr :8000`

### Ré-indexation forcée

```powershell
docker compose down
docker volume rm rag-code-famille_chroma_data
docker compose up -d
```

Ou temporairement : `FORCE_REINGEST: "1"` dans `docker-compose.yml`.

### Docker Desktop ne démarre pas

1. Vérifier que Docker Desktop affiche **Engine running**
2. Tester : `docker ps` (doit lister les conteneurs sans erreur)
3. En cas de blocage : quitter Docker Desktop complètement, relancer, attendre 1–2 min

---

## 15. Conformité cahier des charges

| Exigence | Implémentation | Statut |
|----------|----------------|--------|
| 6 services REST distincts | `/api/extract`, `/segment`, `/vectorize`, `/index`, `/search`, `/chat` | ✅ |
| Extraction PDF structurée | `ExtractionService` — 852 articles | ✅ |
| Segmentation en chunks | `SegmentationService` — overlap 80 tokens | ✅ |
| Embeddings multilingues | `multilingual-e5-large` (1024 dim) | ✅ |
| Base vectorielle persistante | ChromaDB | ✅ |
| Recherche sémantique top-K | `RechercheService` | ✅ |
| Génération LLM sourcée | Claude / OpenAI avec prompts anti-hallucination | ✅ |
| Interface chat web | React + Markdown | ✅ |
| Visionneuse PDF avec page source | `PdfViewer.jsx` + liens `#page=N` | ✅ |
| Déploiement Docker | `docker-compose.yml` backend + frontend | ✅ |
| Documentation API | Swagger `/docs` | ✅ |

---

## 16. Technologies utilisées

### Backend

| Package | Version | Rôle |
|---------|---------|------|
| FastAPI | ≥ 0.115 | API REST |
| Uvicorn | ≥ 0.30 | Serveur ASGI |
| PyMuPDF | ≥ 1.24 | Extraction PDF |
| sentence-transformers | ≥ 3.0 | Embeddings |
| ChromaDB | ≥ 0.5 | Base vectorielle |
| anthropic | ≥ 0.40 | Client Claude |
| openai | ≥ 1.40 | Client OpenAI |

### Frontend

| Package | Version | Rôle |
|---------|---------|------|
| React | 19 | Interface utilisateur |
| Vite | 6 | Build et dev server |
| react-markdown | 10 | Rendu des réponses |
| react-pdf | 9 | Visionneuse PDF |

### Infrastructure

| Outil | Rôle |
|-------|------|
| Docker Compose | Orchestration |
| Nginx Alpine | Serveur frontend + reverse proxy |
| Python 3.12-slim | Runtime backend |

---

## Licence et usage

Projet académique — **DITI5 / IA Appliquée / ISI**.  
Document source : Code de la Famille de la République du Sénégal.

**Avertissement :** cet assistant fournit une aide à la consultation du texte legal. Il ne remplace pas un avis juridique professionnel.
