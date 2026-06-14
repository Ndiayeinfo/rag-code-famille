# Glossaire technique — RAG Code de la Famille

> **Projet :** Assistant juridique RAG — Code de la Famille sénégalais  
> **Public :** Équipe projet, jury, utilisateurs techniques  
> **Version :** 1.0 — Juin 2026

Ce glossaire définit les **termes techniques** utilisés dans le projet, la documentation et la soutenance. Les définitions sont contextualisées pour notre implémentation lorsque pertinent.

---

## Table des matières

- [A](#a) · [B](#b) · [C](#c) · [D](#d) · [E](#e) · [F](#f) · [G](#g) · [H](#h) · [I](#i) · [J](#j) · [K](#k) · [L](#l) · [M](#m) · [N](#n) · [O](#o) · [P](#p) · [Q](#q) · [R](#r) · [S](#s) · [T](#t) · [U](#u) · [V](#v) · [W](#w) · [X](#x)

---

## A

### ADR (Architecture Decision Record)
Document court qui trace une **décision d'architecture** (contexte, choix, conséances). Utilisé dans `docs/architecture.md` (ex. : choix de ChromaDB, port 8080).

### Agent (IA)
Programme autonome capable d'enchaîner plusieurs actions (recherche, appels d'outils, raisonnement). **Non utilisé** dans notre projet : pipeline RAG linéaire à la place.

### Anthropic
Éditeur du modèle **Claude**. Fournisseur LLM principal du projet via l'API Anthropic (`ANTHROPIC_API_KEY`).

### Anti-hallucination
Ensemble de mesures visant à empêcher le LLM d'**inventer** des informations absentes du corpus : RAG, prompt strict, température basse, sources vérifiables.

### API (Application Programming Interface)
Interface permettant à des programmes de commun. Notre backend expose une **API REST** JSON sur le port **8000**.

### API Key (Clé API)
Secret d'authentification pour appeler un service externe (Anthropic, OpenAI, Hugging Face). Stockée dans `.env`, jamais commitée dans Git.

### arc42
**Template standard** de documentation d'architecture logicielle (42 sections). Structure de référence pour `docs/architecture.md`.

### Article (juridique)
Unité normative du Code de la Famille (ex. **Art. 111 — Sexe et âge**). Unité de base de notre extraction et de nos citations.

### ASGI (Asynchronous Server Gateway Interface)
Standard Python pour serveurs web asynchrones. **Uvicorn** (serveur FastAPI) implémente ASGI.

### Assistant juridique
Application IA aidant à **consulter** un texte legal. Notre système **n'est pas** un conseil juridique certifié : il informe et cite, sans remplacer un professionnel.

---

## B

### Backend
Partie **serveur** du système : pipeline RAG, API FastAPI, ChromaDB. Conteneur Docker `rag-backend`, port **8000**.

### Batch (traitement par lot)
Traitement de plusieurs éléments en une passe. Ex. : vectorisation par lots de **32 chunks**, indexation par lots de **100**.

### Bind mount (volume Docker)
Montage d'un **dossier hôte** dans un conteneur. Utilisé pour `data/processed/` et le PDF ; **non utilisé** pour ChromaDB (volume nommé à la place).

### BM25
Algorithme classique de **recherche par mots-clés** (fréquence des termes). Alternative à la recherche sémantique vectorielle ; **non utilisé** dans notre projet.

---

## C

### C4 Model
Modèle de **diagrammes d'architecture** à 4 niveaux : Context, Container, Component, Code. Utilisé dans `docs/architecture.md`.

### Chatbot
Interface conversationnelle textuelle. Notre chatbot est **spécialisé** (RAG sur le Code de la Famille), pas généraliste.

### Chunk (fragment)
Morceau de texte issu de la **segmentation** d'un article. Taille max : **500 tokens**, overlap : **80 tokens**. Unité indexée dans ChromaDB.

### ChromaDB
Base de données **vectorielle** open source, embarquée et persistante. Stocke les embeddings et métadonnées des 852 chunks (collection `code_famille_senegal`).

### Claude
Famille de modèles LLM d'**Anthropic**. Modèle par défaut du projet : **Claude Sonnet 4** (`claude-sonnet-4-20250514`).

### CLI (Command Line Interface)
Interface en ligne de commande. Scripts : `extract.py`, `ingest.py`, `chat.py`, `search.py`.

### Collection (ChromaDB)
Ensemble nommé de vecteurs dans ChromaDB. Nom du projet : **`code_famille_senegal`**.

### Conteneur (Docker)
Unité d'exécution isolée empaquetant une application et ses dépendances. Nous en avons **deux** : `rag-backend`, `rag-frontend`.

### Contexte (LLM)
Texte injecté dans le prompt du LLM avant génération. En RAG : les **top-K articles** retrouvés par la recherche vectorielle.

### CORS (Cross-Origin Resource Sharing)
Mécanisme HTTP autorisant un frontend à appeler une API sur un autre domaine/port. Actuellement `*` en dev ; à restreindre en production.

### Corpus
Ensemble de documents source. Ici : le **PDF officiel** du Code de la Famille (852 articles extraits).

### Cosinus (similarité)
Métrique de proximité entre deux vecteurs (−1 à 1). ChromaDB utilise l'espace **cosinus** (`hnsw:space: cosine`).

### CPU-only (PyTorch)
Version de PyTorch **sans CUDA/GPU**. Utilisée dans le Dockerfile pour réduire la taille de l'image Docker.

---

## D

### Dense retrieval
Recherche par **similarité de vecteurs denses** (embeddings). Opposé au sparse retrieval (BM25). Méthode utilisée par notre `RechercheService`.

### Dimension (embedding)
Taille du vecteur produit par le modèle d'embedding. **1024** pour `multilingual-e5-large`.

### Disclaimer
Avertissement legal affiché à l'utilisateur : l'outil **n'est pas** un avis juridique professionnel.

### Docker
Plateforme de **conteneurisation**. Permet de lancer backend + frontend avec `docker compose up -d`.

### Docker Compose
Outil d'**orchestration** multi-conteneurs. Fichier : `docker-compose.yml` (backend, frontend, volumes, healthchecks).

### Document-grounded
Qualifie un système IA dont les réponses sont **ancrées** dans des documents source vérifiables (RAG).

---

## E

### Embedding (plongement vectoriel)
Représentation **numérique** d'un texte sous forme de vecteur. Textes sémantiquement proches → vecteurs proches. Produits par `sentence-transformers`.

### e5-large
Modèle d'embedding **`intfloat/multilingual-e5-large`**. Multilingue, 1024 dimensions, recommandé par le cahier des charges ISI.

### Endpoint
URL d'une route API. Ex. : `POST /api/chat`, `POST /api/search`.

### Extraction (Service 1)
Étape convertissant le **PDF** en JSON structuré (`articles.json`). Technologie : **PyMuPDF** + regex.

---

## F

### Fallback (repli)
Comportement de secours si le composant principal échoue. Ex. : mode **`retrieval-only`** si aucune clé LLM n'est configurée.

### FastAPI
Framework Python pour APIs REST modernes. Validation **Pydantic**, doc **Swagger** auto, performance ASGI. Point d'entrée : `src/api/main.py`.

### Fenêtre de contexte
Quantité maximale de texte qu'un modèle peut traiter en une fois. Motivation du **chunking** (articles longs découpés).

### Fine-tuning
Réentraînement d'un modèle pré-entraîné sur un jeu de données spécifique. **Non utilisé** : nous faisons du prompt engineering uniquement.

### Frontend
Partie **interface utilisateur** : React, chat, visionneuse PDF. Conteneur `rag-frontend`, port **8080** (Nginx).

---

## G

### Generation (génération)
Production de texte par un LLM. Service 6 : `POST /api/chat` → réponse en français avec citations.

### Git / .gitignore
Système de versionnement. `.env` (clés API) est **exclu** du dépôt via `.gitignore`.

### GPU (Graphics Processing Unit)
Processeur accélérant l'inférence ML. **Non requis** pour notre déploiement (CPU + API Claude cloud).

---

## H

### Hallucination
Production par un LLM d'informations **fausses ou inventées** présentées comme vraies. Risque majeur en juridique ; mitigé par le RAG et les prompts stricts.

### Healthcheck
Vérification automatique de l'état d'un service. Backend : `GET /health` toutes les 30 s ; frontend démarre quand backend est `healthy`.

### HF_TOKEN
Token **Hugging Face** (optionnel) accélérant le téléchargement du modèle d'embedding. Variable `.env`.

### HNSW (Hierarchical Navigable Small World)
Algorithme d'index approximatif pour recherche vectorielle rapide. Utilisé en interne par ChromaDB.

### Hugging Face
Plateforme hébergeant des modèques open source (ex. `multilingual-e5-large`). Téléchargement au premier démarrage Docker.

---

## I

### Indexation (Service 4)
Stockage des chunks **vectorisés** dans ChromaDB. Endpoint : `POST /api/index`.

### Ingestion
Pipeline **complet offline** : extraction → segmentation → vectorisation → indexation. Script : `scripts/ingest.py`.

### ISO 25010
Norme de **qualité logicielle** (fiabilité, maintenabilité, etc.). Référence pour les exigences qualité dans `architecture.md`.

---

## J

### JSON (JavaScript Object Notation)
Format d'échange de données structurées. Fichiers intermédiaires : `articles.json`, `chunks.json` ; API REST en JSON.

---

## K

### Top-K
Les **K résultats** les plus pertinents d'une recherche. Défaut : **K = 4** (`TOP_K_DEFAULT`), configurable de 1 à 10.

---

## L

### Lazy loading (chargement paresseux)
Instanciation d'un service **à la première utilisation**. Pattern dans `src/rag.py` (singletons pour embedding, ChromaDB, LLM).

### LLM (Large Language Model)
Grand modèle de langage génératif. Ex. : **Claude Sonnet 4**, GPT-4o-mini. Utilisé pour reformuler les articles retrouvés.

### Livre / Chapitre / Section
Niveaux de **structure hiérarchique** du Code de la Famille. Métadonnées extraites avec chaque article.

---

## M

### Markdown
Langage de balisage léger (`**gras**`, listes). Rendu des réponses chat via **react-markdown**.

### Métadonnées
Données descriptives associées à un chunk : `id_article`, `titre_article`, `page`, `livre`, `chapitre`. Stockées dans ChromaDB.

### Modèle C4
Voir **C4 Model**.

### Module (Python)
Fichier ou package regroupant une responsabilité. Ex. : `src/extraction/`, `src/recherche/`.

---

## N

### Named volume (volume Docker nommé)
Volume Docker géré par Docker (pas un dossier hôte direct). **`chroma_data`** et **`hf_cache`** — évite les problèmes ChromaDB sous Windows.

### Nginx
Serveur web et **reverse proxy**. Sert le frontend React et proxifie `/api/` et `/documents/` vers le backend.

### Normalisation (embeddings)
Mise à l'échelle des vecteurs (norme unitaire). Activée via `normalize_embeddings=True` pour la similarité cosinus.

---

## O

### Offline / Online (phases RAG)
- **Offline** : ingestion (PDF → ChromaDB), exécutée au démarrage Docker ;
- **Online** : requête utilisateur (question → réponse), temps réel.

### OpenAI
Fournisseur alternatif de LLM (GPT). Supporté via `OPENAI_API_KEY` si `LLM_PROVIDER=openai`.

### OpenAPI
Spécification standard des APIs REST. Auto-générée par FastAPI → **Swagger UI** (`/docs`).

### Overlap (chevauchement)
Recouvrement entre chunks consécutifs d'un même article. **80 tokens** — évite de couper une idée juridique.

---

## P

### passage: (préfixe E5)
Préfixe ajouté aux **documents** avant vectorisation (convention du modèle E5). Ex. : `passage: L'âge minimum…`

### PDF.js
Bibliothèque Mozilla de rendu PDF dans le navigateur. Utilisée via **react-pdf** dans la visionneuse intégrée.

### PersistentClient (ChromaDB)
Client ChromaDB stockant l'index sur **disque** (persistance entre redémarrages).

### Pipeline RAG
Enchaînement des étapes : extraction → segmentation → vectorisation → indexation → recherche → réponse.

### Port
Numéro réseau d'écoute. Frontend **8080**, backend **8000** (évite conflit WSL sur 5173).

### Prompt engineering
Conception de **prompts** (instructions système + utilisateur) pour guider le LLM. Fichier : `src/reponse/prompts.py`.

### Proxy (reverse proxy)
Intermédiaire relayant les requêtes. Nginx proxifie `/api/*` vers `backend:8000`.

### Pydantic
Bibliothèque de **validation de données** Python. Schémas request/response dans `src/api/schemas.py`.

### PyMuPDF (fitz)
Bibliothèque Python d'extraction texte/structure depuis PDF. Cœur du Service 1 (Extraction).

### PyTorch
Framework deep learning sous-jacent à **sentence-transformers**. Version **CPU-only** dans Docker.

---

## Q

### query: (préfixe E5)
Préfixe ajouté à la **question** utilisateur avant encodage (convention E5). Ex. : `query: Quel âge pour se marier ?`

---

## R

### RAG (Retrieval-Augmented Generation)
Architecture IA : **retrieval** (recherche documentaire) + **generation** (LLM enrichi par le contexte retrouvé). Cœur du projet.

### RAGAS
Framework d'**évaluation** automatique des systèmes RAG (faithfulness, relevancy). Perspective d'évolution, non implémenté.

### React
Bibliothèque JavaScript pour interfaces utilisateur. Version **19** ; composants : `ChatPanel`, `PdfViewer`.

### Regex (expression régulière)
Motif textuel pour détecter des structures. Utilisé pour repérer `Article N`, `LIVRE`, `CHAPITRE` dans le PDF.

### REST (Representational State Transfer)
Style d'API HTTP basé sur des **verbes** (GET, POST) et des ressources URL. Nos 6 services sont des endpoints REST.

### Retrieval (recherche documentaire)
Étape retrouvant les passages pertinents dans le corpus. Service 5 : `POST /api/search`.

### Retrieval-only
Mode dégradé **sans LLM** : affichage direct des articles trouvés. Activé si aucune clé API Claude/OpenAI.

### Reverse proxy
Voir **Proxy**.

---

## S

### Score (de pertinence)
Mesure de similarité question ↔ article. Calcul : **`1 − distance_cosinus`** (0 à 1, plus haut = plus pertinent).

### Segmentation (Service 2)
Découpe des articles en **chunks**. Endpoint : `POST /api/segment` → `chunks.json`.

### Sentence-transformers
Bibliothèque Hugging Face pour **embeddings** de phrases. Charge `multilingual-e5-large`.

### Service Layer
Pattern architectural : logique métier isolée dans `src/*/service.py`, distincte de la couche API HTTP.

### Singleton
Instance unique partagée (ex. modèle embedding chargé une seule fois). Implémenté dans `src/rag.py`.

### Similarité cosinus
Voir **Cosinus**.

### SPA (Single Page Application)
Application web chargeant une seule page HTML ; navigation côté client. Notre frontend React buildé par Vite.

### Sparse retrieval
Recherche par correspondance de termes (BM25). Opposé au **dense retrieval** vectoriel.

### Swagger UI
Interface web interactive de documentation API. URL : **http://localhost:8000/docs**.

---

## T

### Température (LLM)
Paramètre contrôlant la **créativité** du LLM (0 = déterministe, 1 = créatif). Projet : **0,2** (faible, adapté au juridique).

### Token
Unité sub-mot du texte pour les modèles NLP. Chunk max : **500 tokens** ; overlap : **80 tokens**.

### Transformers
Architecture neuronale (BERT, E5, etc.) pour NLP. Base de sentence-transformers et des LLM modernes.

---

## U

### Upsert
Opération base de données : **insérer ou mettre à jour**. ChromaDB `upsert` lors de l'indexation par lots.

### Uvicorn
Serveur ASGI Python lançant FastAPI. Commande Docker : `uvicorn src.api.main:app --host 0.0.0.0 --port 8000`.

---

## V

### Vectorisation (Service 3)
Conversion des chunks texte en **vecteurs numériques** (embeddings). Endpoint : `POST /api/vectorize`.

### Vector DB (base vectorielle)
Base optimisée pour la **recherche par similarité** de vecteurs. Ex. : **ChromaDB**.

### Vite
Outil de build et dev server pour le frontend React. Dev : port 5173 ; prod : build statique servi par Nginx.

### Volume (Docker)
Stockage persistant pour conteneurs. `chroma_data`, `hf_cache`, bind mounts.

---

## W

### Worker (PDF.js)
Thread JavaScript traitant le rendu PDF en arrière-plan. Intégré au **bundle JS** (`pdfSetup.js`) pour fiabilité Nginx.

### WSL (Windows Subsystem for Linux)
Couche Linux sous Windows, utilisée par Docker Desktop. Source de conflit port **5173** → migration vers **8080**.

---

## X

### XML / OpenAPI
OpenAPI décrit l'API en YAML/JSON ; accessible via `/openapi.json`.

---

## Index thématique rapide

| Thème | Termes clés |
|-------|-------------|
| **RAG** | RAG, retrieval, generation, contexte, document-grounded, top-K |
| **Données** | PDF, article, chunk, corpus, extraction, segmentation |
| **Vecteurs** | embedding, e5-large, ChromaDB, cosinus, vectorisation, indexation |
| **LLM** | Claude, prompt engineering, température, hallucination, anti-hallucination |
| **API** | REST, FastAPI, endpoint, Swagger, OpenAPI, Pydantic |
| **Frontend** | React, Vite, Nginx, PDF.js, Markdown, SPA |
| **DevOps** | Docker, Compose, conteneur, volume, healthcheck, bind mount |
| **Qualité** | score, test conformité, retrieval-only, fallback |
| **Doc** | arc42, C4, ADR, glossaire, FAQ |

---

## Acronymes

| Acronyme | Signification |
|----------|---------------|
| ADR | Architecture Decision Record |
| API | Application Programming Interface |
| ASGI | Asynchronous Server Gateway Interface |
| BM25 | Best Matching 25 (recherche lexicale) |
| CLI | Command Line Interface |
| CORS | Cross-Origin Resource Sharing |
| CPU | Central Processing Unit |
| GPU | Graphics Processing Unit |
| HF | Hugging Face |
| HNSW | Hierarchical Navigable Small World |
| JSON | JavaScript Object Notation |
| LLM | Large Language Model |
| NLP | Natural Language Processing |
| PDF | Portable Document Format |
| RAG | Retrieval-Augmented Generation |
| REST | Representational State Transfer |
| RGPD | Règlement Général sur la Protection des Données |
| SPA | Single Page Application |
| WSL | Windows Subsystem for Linux |

---

## Documents complémentaires

| Document | Lien |
|----------|------|
| Guide d'installation | [README.md](../README.md) |
| Architecture | [architecture.md](architecture.md) |
| Présentation | [presentation.md](presentation.md) |
| FAQ jury | [faq-jury.md](faq-jury.md) |

---

*Thierno Maadjou SOW · Ahmadou Macka DIALLO · Youssou NDIAYE — DITI5 IA Appliquée — ISI — Juin 2026*
