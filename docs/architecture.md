# Document d'architecture — RAG Code de la Famille

> **Statut :** Validé  
> **Version :** 1.0  
> **Date :** 14 juin 2026  
> **Périmètre :** Système complet (backend, frontend, déploiement Docker)  
> **Référentiels :** [arc42](https://arc42.org/), [modèle C4](https://c4model.com/), ISO/IEC/IEEE 42010

---

## Historique des révisions

| Version | Date | Auteur | Description |
|---------|------|--------|-------------|
| 1.0 | 14/06/2026 | Équipe projet ISI | Version initiale |

---

## Table des matières

1. [Introduction et objectifs](#1-introduction-et-objectifs)
2. [Contraintes](#2-contraintes)
3. [Contexte et périmètre](#3-contexte-et-périmètre)
4. [Stratégie de solution](#4-stratégie-de-solution)
5. [Vue des blocs de construction](#5-vue-des-blocs-de-construction)
6. [Vue d'exécution](#6-vue-dexécution)
7. [Vue de déploiement](#7-vue-de-déploiement)
8. [Concepts transversaux](#8-concepts-transversaux)
9. [Décisions d'architecture (ADR)](#9-décisions-darchitecture-adr)
10. [Exigences qualité](#10-exigences-qualité)
11. [Risques et dette technique](#11-risques-et-dette-technique)
12. [Glossaire](#12-glossaire)

---

## 1. Introduction et objectifs

### 1.1 Contexte métier

Le **Code de la Famille sénégalais** est un texte juridique dense (852 articles) difficile à consulter pour le grand public. Ce projet implémente un **assistant juridique conversationnel** capable de :

- comprendre une question en langage naturel (français) ;
- retrouver les articles pertinents par recherche sémantique ;
- produire une réponse structurée et sourcée ;
- permettre la vérification directe dans le PDF officiel.

### 1.2 Objectifs architecturaux

| ID | Objectif | Indicateur de succès |
|----|----------|----------------------|
| O1 | Traçabilité des réponses | Chaque réponse cite des articles avec numéro et page |
| O2 | Modularité du pipeline | 6 services REST indépendants et testables |
| O3 | Reproductibilité | Démarrage automatisé via Docker Compose |
| O4 | Fiabilité documentaire | Réponses limitées au corpus indexé (anti-hallucination) |
| O5 | Maintenabilité | Séparation claire ingestion / recherche / génération |

### 1.3 Parties prenantes

| Rôle | Intérêt |
|------|---------|
| Utilisateur final | Obtenir une réponse claire et vérifiable |
| Évaluateur / jury ISI | Conformité au cahier des charges (6 services REST) |
| Développeur | Extensibilité (nouveau LLM, nouveau corpus) |
| Ops / déploiement | Conteneurisation, healthchecks, volumes persistants |

### 1.4 Hors périmètre

- Authentification et gestion des utilisateurs
- Multi-tenant et isolation des données
- Mise à jour automatique du corpus législatif
- Conseil juridique certifié (disclaimer : aide à la consultation uniquement)

---

## 2. Contraintes

### 2.1 Contraintes techniques

| ID | Contrainte | Impact architectural |
|----|------------|----------------------|
| CT1 | Corpus unique : PDF du Code de la Famille | Pipeline d'extraction spécialisé (PyMuPDF + regex) |
| CT2 | Cahier des charges : 6 services REST distincts | Découpage modulaire `src/{extraction,…,reponse}/` |
| CT3 | Embeddings multilingues (français) | Modèle `intfloat/multilingual-e5-large` |
| CT4 | Déploiement local / Docker Desktop | Images slim, PyTorch CPU-only |
| CT5 | Windows + WSL2 | Volume ChromaDB nommé (incompatibilité bind mount Win/Linux) |
| CT6 | Latence LLM externe | Timeout proxy Nginx 300 s, fallback retrieval-only |

### 2.2 Contraintes réglementaires et éthiques

- Les réponses ne doivent **pas inventer** de dispositions légales absentes du corpus.
- Le système affiche un **avertissement** : ne remplace pas un avis juridique professionnel.
- Les clés API (Anthropic, OpenAI) sont stockées dans `.env`, **exclues du dépôt Git**.

### 2.3 Contraintes d'exploitation

| Paramètre | Valeur |
|-----------|--------|
| Premier démarrage (ingestion) | 10–20 min (téléchargement modèle + indexation) |
| RAM recommandée | 8 Go minimum, 16 Go conseillé |
| Espace disque | ~3 Go (modèle HF + ChromaDB + images Docker) |
| Ports exposés | 8080 (frontend), 8000 (backend API) |

---

## 3. Contexte et périmètre

### 3.1 Diagramme de contexte système (C4 — Niveau 1)

```mermaid
C4Context
    title Diagramme de contexte — RAG Code de la Famille

    Person(user, "Utilisateur", "Citoyen, étudiant ou professionnel consultant le Code de la Famille")

    System(rag, "RAG Code de la Famille", "Assistant juridique conversationnel avec recherche sémantique et visionneuse PDF")

    System_Ext(claude, "API Anthropic (Claude)", "Génération de réponses en langage naturel")
    System_Ext(openai, "API OpenAI", "Alternative LLM (optionnelle)")
    System_Ext(hf, "Hugging Face Hub", "Téléchargement du modèle d'embedding")

    Rel(user, rag, "Pose des questions, consulte sources PDF", "HTTPS")
    Rel(rag, claude, "Génère réponses sourcées", "HTTPS / REST")
    Rel(rag, openai, "Alternative LLM", "HTTPS / REST")
    Rel(rag, hf, "Télécharge multilingual-e5-large", "HTTPS")
```

### 3.2 Flux de données au niveau système

```mermaid
flowchart LR
    U[Utilisateur] -->|question| RAG[Système RAG]
    RAG -->|top-K articles| RAG
    RAG -->|contexte + question| LLM[LLM externe]
    LLM -->|réponse| RAG
    RAG -->|réponse + sources| U
    U -->|clic source| RAG
    RAG -->|page PDF| U
```

---

## 4. Stratégie de solution

### 4.1 Approche retenue : RAG classique en pipeline

Le système suit le patron **Retrieval-Augmented Generation** en deux phases :

1. **Phase offline (ingestion)** : PDF → articles → chunks → embeddings → ChromaDB
2. **Phase online (requête)** : question → embedding → recherche vectorielle → prompt LLM → réponse

```mermaid
flowchart LR
    subgraph Offline["Phase offline (ingestion)"]
        PDF[PDF] --> E[Extraction]
        E --> S[Segmentation]
        S --> V[Vectorisation]
        V --> I[Indexation]
        I --> DB[(ChromaDB)]
    end

    subgraph Online["Phase online (requête)"]
        Q[Question] --> R[Recherche]
        R --> DB
        R --> P[Prompt]
        P --> L[LLM]
        L --> REP[Réponse sourcée]
    end
```

### 4.2 Principes directeurs

| Principe | Application |
|----------|-------------|
| **Separation of Concerns** | Un service = une responsabilité (extraction, segmentation, …) |
| **Single Source of Truth** | `CODE-DE-LA-FAMILLE.pdf` → `articles.json` → ChromaDB |
| **Fail-safe LLM** | Mode `retrieval-only` si clé API absente |
| **Lazy loading** | Services RAG instanciés à la demande (`src/rag.py`) |
| **Idempotence ingestion** | Skip si ChromaDB non vide (`FORCE_REINGEST=0`) |
| **Configuration externalisée** | Variables d'environnement via `.env` + `docker-compose.yml` |

### 4.3 Patterns appliqués

| Pattern | Composant | Justification |
|---------|-----------|---------------|
| **Service Layer** | `src/*/service.py` | Logique métier isolée des endpoints HTTP |
| **Singleton lazy** | `src/rag.py` | Évite rechargement du modèle embedding à chaque requête |
| **Reverse Proxy** | Nginx (frontend) | Un seul point d'entrée utilisateur (CORS, PDF, API) |
| **Health Check** | `GET /health` + Docker healthcheck | Orchestration `depends_on: service_healthy` |
| **Strangler / API Gateway léger** | Nginx proxy `/api/` | Frontend découplé du port backend |

---

## 5. Vue des blocs de construction

### 5.1 Diagramme des conteneurs (C4 — Niveau 2)

```mermaid
C4Container
    title Diagramme des conteneurs

    Person(user, "Utilisateur")

    Container_Boundary(docker, "Docker Compose") {
        Container(frontend, "Frontend", "React 19, Nginx", "Interface chat, visionneuse PDF, proxy API")
        Container(backend, "Backend API", "Python 3.12, FastAPI", "6 services REST, orchestration RAG")
        ContainerDb(chroma, "ChromaDB", "Base vectorielle embarquée", "852 embeddings, métadonnées articles")
        ContainerDb(files, "Fichiers locaux", "JSON + PDF", "articles.json, chunks.json, PDF source")
        ContainerDb(hfcache, "Cache HF", "Volume Docker", "Modèle sentence-transformers")
    }

    System_Ext(llm, "LLM API", "Claude / OpenAI")
    System_Ext(hf, "Hugging Face Hub", "Modèles open source")

    Rel(user, frontend, "HTTPS :8080")
    Rel(frontend, backend, "Proxy /api/, /documents/", "HTTP interne")
    Rel(backend, chroma, "Requêtes vectorielles", "Python client")
    Rel(backend, files, "Lecture/écriture JSON, PDF")
    Rel(backend, hfcache, "Chargement modèle")
    Rel(backend, llm, "Génération réponse", "HTTPS")
    Rel(backend, hf, "Téléchargement modèle (1er run)", "HTTPS")
```

### 5.2 Décomposition backend — Composants (C4 — Niveau 3)

```mermaid
flowchart TB
    subgraph API["Couche API (src/api/)"]
        MAIN[main.py<br/>FastAPI routes]
        SCHEMAS[schemas.py<br/>Pydantic models]
    end

    subgraph Orchestration["Orchestration (src/rag.py)"]
        RAG[get_recherche / get_reponse<br/>Singletons lazy-loaded]
    end

    subgraph Services["Couche Services métier"]
        S1[ExtractionService<br/>PyMuPDF]
        S2[SegmentationService<br/>Chunking]
        S3[VectorisationService<br/>sentence-transformers]
        S4[IndexationService<br/>ChromaDB client]
        S5[RechercheService<br/>Query embedding + top-K]
        S6[ReponseService<br/>Prompt + LLM]
    end

    subgraph LLM["Couche LLM (src/reponse/)"]
        LLMC[LlmClient<br/>Claude / OpenAI]
        PROMPTS[prompts.py<br/>System + user templates]
    end

    subgraph Config["Configuration"]
        CFG[config.py<br/>.env, chemins, constantes]
    end

    MAIN --> S1 & S2 & S3 & S4 & S5 & S6
    MAIN --> RAG
    RAG --> S3 & S4 & S5 & S6
    S6 --> LLMC --> PROMPTS
    S1 & S2 & S3 & S4 & S5 & S6 --> CFG
```

### 5.3 Décomposition frontend

```mermaid
flowchart TB
    subgraph UI["Frontend React (frontend/src/)"]
        APP[App.jsx<br/>État global, layout]
        CHAT[ChatPanel.jsx<br/>Saisie + historique]
        PDFV[PdfViewer.jsx<br/>react-pdf]
        API_CLIENT[api/chat.js<br/>fetch /api/chat]
        SETUP[pdfSetup.js<br/>Worker PDF.js inline]
    end

    subgraph Proxy["Nginx (frontend/nginx.conf)"]
        NGX[Reverse proxy<br/>:80 → backend:8000]
        STATIC[Fichiers statiques<br/>Vite build /dist]
    end

    APP --> CHAT & PDFV
    CHAT --> API_CLIENT
    API_CLIENT --> NGX
    PDFV --> SETUP
    NGX --> STATIC
```

### 5.4 Interfaces entre conteneurs

| Source | Cible | Protocole | Contrat |
|--------|-------|-----------|---------|
| Navigateur | Frontend Nginx | HTTP :8080 | HTML, JS, CSS |
| Frontend | Backend | HTTP proxy `/api/*` | JSON REST (OpenAPI 3) |
| Frontend | Backend | HTTP proxy `/documents/*` | PDF statique |
| Backend | ChromaDB | Python API locale | Collection `code_famille_senegal` |
| Backend | LLM externe | HTTPS REST | API Anthropic / OpenAI |
| Scripts CLI | Services Python | Import direct | Même couche `src/` |

### 5.5 Catalogue des services REST

| Service | Module | Endpoint | Responsabilité |
|---------|--------|----------|----------------|
| 1 — Extraction | `src/extraction/` | `POST /api/extract` | PDF → `articles.json` |
| 2 — Segmentation | `src/segmentation/` | `POST /api/segment` | Articles → chunks |
| 3 — Vectorisation | `src/vectorisation/` | `POST /api/vectorize` | Chunks → embeddings |
| 4 — Indexation | `src/indexation/` | `POST /api/index` | Embeddings → ChromaDB |
| 5 — Recherche | `src/recherche/` | `POST /api/search` | Question → top-K |
| 6 — Réponse | `src/reponse/` | `POST /api/chat` | Question → réponse LLM |

---

## 6. Vue d'exécution

### 6.1 Scénario principal : question utilisateur (chat)

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant F as Frontend (React)
    participant N as Nginx
    participant A as FastAPI
    participant R as RechercheService
    participant V as VectorisationService
    participant C as ChromaDB
    participant P as ReponseService
    participant L as LLM (Claude)

    U->>F: Saisit une question
    F->>N: POST /api/chat {question, top_k}
    N->>A: Proxy vers backend:8000

    A->>R: rechercher(question, top_k)
    R->>V: encoder_question(question)
    V-->>R: vecteur query (1024 dim)
    R->>C: query(embeddings, n_results=top_k)
    C-->>R: documents + métadonnées + distances
    R-->>A: liste articles (score, page, texte)

    A->>P: generer(question, articles)
    P->>P: formater_contexte(articles)
    P->>L: messages.create(system + user prompt)
    L-->>P: réponse textuelle
    P-->>A: {reponse, sources, modele}

    A-->>N: JSON ChatResponse
    N-->>F: JSON
    F-->>U: Affiche réponse Markdown + sources

    U->>F: Clic sur une source
    F->>N: GET /documents/CODE-DE-LA-FAMILLE.pdf#page=N
    N->>A: Proxy documents
    A-->>F: Flux PDF
    F-->>U: Visionneuse page N
```

### 6.2 Scénario d'ingestion (démarrage Docker)

```mermaid
sequenceDiagram
    participant E as docker-entrypoint.sh
    participant X as extract.py
    participant I as ingest.py
    participant S as SegmentationService
    participant V as VectorisationService
    participant D as IndexationService
    participant C as ChromaDB

    E->>E: articles.json existe ?
    alt Non
        E->>X: Extraction PDF
        X-->>E: articles.json (852 articles)
    end

    E->>C: Collection non vide ?
    alt Oui (FORCE_REINGEST=0)
        E->>E: Skip ingestion
    else Non
        E->>I: ingest.py --reset
        I->>S: segment(articles)
        S-->>I: chunks.json
        I->>V: vectoriser(chunks)
        V-->>I: chunks + embeddings
        I->>D: creer_collection + indexer
        D->>C: upsert (852 vecteurs)
    end

    E->>E: uvicorn src.api.main:app
```

### 6.3 Scénario de fallback (sans LLM)

```mermaid
sequenceDiagram
    participant A as FastAPI
    participant P as ReponseService
    participant R as RechercheService

    A->>R: rechercher(question)
    R-->>A: articles trouvés
    A->>P: generer(question, articles)
    P->>P: llm.is_available == false
    P->>P: _generer_sans_llm()
    P-->>A: {reponse: extrait articles, modele: retrieval-only}
    A-->>A: HTTP 200 (pas d'appel externe)
```

### 6.4 Gestion des états — Requête chat

| État | Condition | Code HTTP | Comportement |
|------|-----------|-----------|--------------|
| Succès | Articles trouvés + LLM OK | 200 | Réponse complète + sources |
| Succès dégradé | Articles trouvés, pas de LLM | 200 | Mode `retrieval-only` |
| Index indisponible | ChromaDB vide / erreur | 503 | Message `Index indisponible` |
| Erreur LLM | Timeout / clé invalide | 503 | Message `Service indisponible` |
| Question vide | `min_length` non respecté | 422 | Validation Pydantic |

---

## 7. Vue de déploiement

### 7.1 Diagramme de déploiement

```mermaid
flowchart TB
    subgraph Host["Machine hôte (Windows / Linux / macOS)"]
        subgraph Docker["Docker Desktop / Engine"]
            subgraph Network["Réseau bridge docker-compose"]
                FE["rag-frontend<br/>nginx:alpine<br/>:8080 → :80"]
                BE["rag-backend<br/>python:3.12-slim<br/>:8000 → :8000"]
            end

            VOL1[("Volume chroma_data<br/>Index ChromaDB")]
            VOL2[("Volume hf_cache<br/>Modèles HuggingFace")]
            BIND1["Bind mount<br/>data/processed/"]
            BIND2["Bind mount<br/>CODE-DE-LA-FAMILLE.pdf"]
        end

        Browser["Navigateur<br/>localhost:8080"]
    end

    EXT1["api.anthropic.com"]
    EXT2["huggingface.co"]

    Browser --> FE
    FE --> BE
    BE --> VOL1 & VOL2 & BIND1 & BIND2
    BE --> EXT1 & EXT2
```

### 7.2 Topologie réseau

| Service Docker | Nom DNS interne | Port conteneur | Port hôte |
|--------------|-----------------|----------------|-----------|
| frontend | `frontend` | 80 | **8080** |
| backend | `backend` | 8000 | 8000 |

### 7.3 Volumes et persistance

| Volume | Type | Chemin conteneur | Rôle | Criticité |
|--------|------|------------------|------|-----------|
| `chroma_data` | Named volume | `/app/data/chroma` | Index vectoriel | **Haute** — ré-indexation longue |
| `hf_cache` | Named volume | `/app/data/huggingface` | Cache modèle e5-large | Moyenne — re-téléchargeable |
| `data/processed` | Bind mount | `/app/data/processed` | JSON intermédiaires | Moyenne |
| PDF source | Bind mount (ro) | `/app/CODE-DE-LA-FAMILLE.pdf` | Document officiel | Haute |

### 7.4 Configuration des healthchecks

```yaml
# Backend — docker-compose.yml
healthcheck:
  test: GET http://localhost:8000/health
  interval: 30s
  timeout: 10s
  retries: 5
  start_period: 1200s   # 20 min — couvre la première ingestion
```

Le frontend démarre uniquement quand `backend` est `healthy` (`depends_on: condition: service_healthy`).

### 7.5 Environnements

| Environnement | Mode | Particularités |
|-------------|------|----------------|
| **Développement** | Local | `uvicorn --reload` + `npm run dev` (proxy Vite) |
| **Docker local** | Production-like | Compose, volumes persistants |
| **CI / tests** | Éphémère | `test_conformite.py`, `test_frontend.py` |

---

## 8. Concepts transversaux

### 8.1 Sécurité

| Aspect | Mesure actuelle | Recommandation production |
|--------|-----------------|---------------------------|
| Secrets | `.env` (gitignored) | Vault / secrets Docker |
| CORS | `allow_origins=["*"]` | Restreindre au domaine frontend |
| Authentification | Aucune | OAuth2 / API key si exposé publiquement |
| Transport | HTTP local | TLS (reverse proxy Traefik / Caddy) |
| Upload PDF | Endpoint `/api/extract` | Limiter taille, scanner, auth |

### 8.2 Configuration

```mermaid
flowchart LR
    ENV[".env"] --> CFG["src/config.py"]
    COMPOSE["docker-compose.yml<br/>environment:"] --> CFG
    DEFAULTS["Valeurs par défaut<br/>config.py"] --> CFG
    CFG --> SVC["Services métier"]
```

**Règle :** toute modification de `EMBEDDING_MODEL` impose une **ré-indexation complète** (`FORCE_REINGEST=1`).

### 8.3 Stratégie d'embedding (modèle E5)

| Type de texte | Préfixe | Exemple |
|---------------|---------|---------|
| Document (chunk) | `passage: ` | `passage: L'âge minimum...` |
| Requête (question) | `query: ` | `query: Quel âge pour se marier ?` |

Les embeddings sont **normalisés** (`normalize_embeddings=True`) ; la similarité cosinus est utilisée dans ChromaDB (`hnsw:space: cosine`).

### 8.4 Ingénierie des prompts (anti-hallucination)

| Élément | Contenu |
|---------|---------|
| `SYSTEM_PROMPT` | Expert juridique, citations obligatoires, pas d'invention |
| `USER_PROMPT_TEMPLATE` | Articles formatés + question |
| Température LLM | 0.2 (faible créativité) |
| Contexte | Uniquement top-K articles retrouvés |

### 8.5 Observabilité

| Mécanisme | Emplacement |
|-----------|-------------|
| Logs Uvicorn | `stdout` conteneur backend |
| Logs Nginx | `stdout` conteneur frontend |
| Health endpoint | `GET /health` → `{status, services}` |
| OpenAPI | `GET /docs`, `GET /openapi.json` |
| Métrique modèle | Champ `modele` dans `ChatResponse` |

### 8.6 Gestion des erreurs

| Couche | Stratégie |
|--------|-----------|
| API FastAPI | `HTTPException` avec codes 404, 422, 500, 503 |
| LLM | Fallback `retrieval-only` si clé absente ; 503 si erreur réseau |
| ChromaDB | Refresh collection à chaque requête (`src/rag.py`) |
| Frontend | Message d'erreur utilisateur via `catch` dans `sendChat` |

---

## 9. Décisions d'architecture (ADR)

> Format : [ADR — Architecture Decision Records](https://adr.github.io/) (Nygard)

### ADR-001 — Pipeline RAG en 6 micro-services REST

| | |
|---|---|
| **Statut** | Accepté |
| **Contexte** | Cahier des charges ISI impose 6 services distincts |
| **Décision** | Un module Python par service, exposé via FastAPI |
| **Conséquences** | ✅ Testabilité, conformité. ⚠️ Latence légèrement supérieure à un monolithe interne |

### ADR-002 — ChromaDB en base vectorielle embarquée

| | |
|---|---|
| **Statut** | Accepté |
| **Contexte** | Besoin de persistance locale sans infrastructure externe |
| **Alternatives** | Pinecone, Weaviate, FAISS fichier |
| **Décision** | ChromaDB `PersistentClient` avec volume Docker nommé |
| **Conséquences** | ✅ Simple, gratuit. ⚠️ Scalabilité horizontale limitée |

### ADR-003 — Modèle intfloat/multilingual-e5-large

| | |
|---|---|
| **Statut** | Accepté |
| **Contexte** | Corpus en français, recherche sémantique multilingue |
| **Décision** | e5-large (1024 dim) avec préfixes `query:` / `passage:` |
| **Conséquences** | ✅ Haute précision (Art. 111 score ~0.86). ⚠️ ~2 Go, CPU lent |

### ADR-004 — Claude comme LLM principal

| | |
|---|---|
| **Statut** | Accepté |
| **Contexte** | Qualité rédactionnelle en français, consignes anti-hallucination |
| **Décision** | `LlmClient` avec auto-détection Claude > OpenAI |
| **Conséquences** | ✅ Qualité. ⚠️ Dépendance réseau et coût API |

### ADR-005 — Frontend séparé (React) + Nginx reverse proxy

| | |
|---|---|
| **Statut** | Accepté |
| **Contexte** | Interface riche (chat Markdown, PDF), découplage UI/API |
| **Décision** | SPA React buildée, servie par Nginx, proxy `/api/` |
| **Conséquences** | ✅ Un seul port utilisateur (8080). ✅ CORS simplifié |

### ADR-006 — Port 8080 pour le frontend (Windows)

| | |
|---|---|
| **Statut** | Accepté |
| **Contexte** | Conflit `wslrelay` sur `[::1]:5173` sous Windows |
| **Décision** | Mapper `8080:80` dans docker-compose |
| **Conséquences** | ✅ Accessibilité fiable. ⚠️ Port non standard Vite |

### ADR-007 — Worker PDF.js intégré au bundle JavaScript

| | |
|---|---|
| **Statut** | Accepté |
| **Contexte** | Échec chargement worker `.mjs` via Nginx (MIME, module workers) |
| **Décision** | `globalThis.pdfjsWorker` dans `pdfSetup.js` (import statique) |
| **Conséquences** | ✅ Visionneuse fiable. ⚠️ Bundle JS ~2 Mo |

### ADR-008 — PyTorch CPU-only dans l'image Docker

| | |
|---|---|
| **Statut** | Accepté |
| **Contexte** | CUDA inutile en déploiement local/Docker CPU |
| **Décision** | `pip install torch --index-url …/cpu` avant `requirements.txt` |
| **Conséquences** | ✅ Image ~2 Go plus légère. ⚠️ Vectorisation plus lente |

---

## 10. Exigences qualité

### 10.1 Scénarios de qualité

| ID | Exigence | Tactique architecturale | Mesure |
|----|----------|-------------------------|--------|
| Q1 | Pertinence des sources | e5-large + préfixes E5 | Top-1 Art. 111 pour question âge mariage |
| Q2 | Fidélité juridique | Prompt contraint + top-K limité | Audit manuel + température 0.2 |
| Q3 | Disponibilité | Healthcheck + restart policy | `docker compose ps` → healthy |
| Q4 | Temps de réponse chat | Singleton embedding, ChromaDB local | < 30 s (hors 1er chargement modèle) |
| Q5 | Maintenabilité | 1 service = 1 module | 6 endpoints testables indépendamment |
| Q6 | Portabilité | Docker Compose | Démarrage identique Win/Linux/macOS |

### 10.2 Matrice de priorités (ISO 25010 simplifiée)

```
                    Impact utilisateur
                 Faible         Élevé
Fiabilité    [ Q3 Disponibilité ] [ Q2 Fidélité juridique ]
             [ Q4 Performance   ] [ Q1 Pertinence sources  ]
Maintenabilité                  [ Q5 Modularité            ]
Portabilité                     [ Q6 Docker                ]
```

---

## 11. Risques et dette technique

### 11.1 Registre des risques

| ID | Risque | Probabilité | Impact | Mitigation |
|----|--------|-------------|--------|------------|
| R1 | Hallucination LLM | Moyenne | Élevé | Prompt strict, top-K limité, sources affichées |
| R2 | Indisponibilité API Claude | Faible | Moyen | Fallback retrieval-only |
| R3 | Corpus obsolète | Élevé | Moyen | Procédure ré-ingestion documentée |
| R4 | Corruption ChromaDB (Windows) | Faible | Élevé | Volume Docker nommé (ADR-002) |
| R5 | Lenteur premier démarrage | Élevé | Faible | `start_period: 1200s`, logs explicites |
| R6 | Bundle frontend volumineux | Moyenne | Faible | Code-splitting (dette acceptée) |

### 11.2 Dette technique connue

| Élément | Description | Priorité correction |
|---------|-------------|---------------------|
| CORS ouvert (`*`) | Acceptable en dev, à restreindre en prod | Moyenne |
| Pas d'authentification | Système ouvert sur le réseau local | Basse (contexte académique) |
| Chunk = 1 article (souvent) | Segmentation peu granulaire sur articles courts | Basse |
| Pas de cache de réponses | Chaque question re-interroge LLM | Basse |
| Tests unitaires limités | Tests d'intégration seulement | Moyenne |

---

## 12. Glossaire

| Terme | Définition |
|-------|------------|
| **RAG** | Retrieval-Augmented Generation — enrichir un LLM avec des documents retrouvés |
| **Chunk** | Fragment de texte issu de la segmentation d'un article |
| **Embedding** | Représentation vectorielle d'un texte dans un espace de similarité |
| **ChromaDB** | Base de données vectorielle open source (similarité cosinus) |
| **Top-K** | Les K résultats les plus pertinents retournés par la recherche |
| **e5-large** | Modèle d'embedding multilingue `intfloat/multilingual-e5-large` |
| **retrieval-only** | Mode dégradé sans LLM : affichage direct des articles trouvés |
| **arc42** | Template standard de documentation d'architecture (42 sections) |
| **C4** | Modèle de diagrammes : Context, Container, Component, Code |
| **ADR** | Architecture Decision Record — trace d'une décision technique |

> **Glossaire complet :** voir [glossaire.md](glossaire.md) — 100+ termes techniques définis.

---

## Références

- [README du projet](../README.md) — guide d'installation et d'utilisation
- [OpenAPI / Swagger](http://localhost:8000/docs) — contrat API (runtime)
- [arc42 — Template officiel](https://arc42.org/download)
- [C4 Model](https://c4model.com/)
- [Mozilla PDF.js](https://mozilla.github.io/pdf.js/)
- [Sentence-Transformers E5](https://huggingface.co/intfloat/multilingual-e5-large)

---

*Document maintenu par l'équipe projet — DITI5 / IA Appliquée / ISI.*
