# Questions fréquentes — Jury et audience (FAQ soutenance)

> **Projet :** RAG Code de la Famille — Assistant juridique sénégalais  
> **Équipe :** Thierno Maadjou SOW · Ahmadou Macka DIALLO · Youssou NDIAYE  
> **Public visé :** Jury académique, enseignants, pairs, visiteurs techniques  
> **Version :** 1.0 — Juin 2026

Ce document recense les questions les plus probables lors de la soutenance, avec des **réponses suggérées** prêtes à l'emploi. Adaptez le ton à l'interlocuteur (jury technique vs. jury métier).

---

## Table des matières

1. [Contexte et objectifs du projet](#1-contexte-et-objectifs-du-projet)
2. [RAG et intelligence artificielle](#2-rag-et-intelligence-artificielle)
3. [Architecture et les 6 services REST](#3-architecture-et-les-6-services-rest)
4. [Extraction, segmentation et corpus](#4-extraction-segmentation-et-corpus)
5. [Embeddings, ChromaDB et recherche](#5-embeddings-chromadb-et-recherche)
6. [LLM, prompts et anti-hallucination](#6-llm-prompts-et-anti-hallucination)
7. [Interface utilisateur et expérience](#7-interface-utilisateur-et-expérience)
8. [Docker, déploiement et exploitation](#8-docker-déploiement-et-exploitation)
9. [Tests, résultats et métriques](#9-tests-résultats-et-métriques)
10. [Sécurité, confidentialité et éthique](#10-sécurité-confidentialité-et-éthique)
11. [Aspects juridiques et métier](#11-aspects-juridiques-et-métier)
12. [Comparaisons et choix technologiques](#12-comparaisons-et-choix-technologiques)
13. [Limites, risques et perspectives](#13-limites-risques-et-perspectives)
14. [Questions pièges et réponses défensives](#14-questions-pièges-et-réponses-défensives)

---

## 1. Contexte et objectifs du projet

### Q1.1 — De quoi parle exactement votre projet ?

**Réponse :** Nous avons conçu un **assistant juridique conversationnel** spécialisé dans le **Code de la Famille sénégalais**. L'utilisateur pose une question en français ; le système retrouve les articles pertinents par recherche sémantique, génère une réponse structurée avec Claude, et permet de vérifier chaque citation dans le PDF officiel à la page exacte.

---

### Q1.2 — Quel problème concret résolvez-vous ?

**Réponse :** Le Code de la Famille compte **852 articles** dans un PDF difficile à parcourir. Une recherche par mots-clés est limitée (synonymes, formulations variées). Notre système permet de **trouver l'article pertinent en langage naturel** et de **vérifier la source** — transparence et accessibilité pour le citoyen, l'étudiant ou le professionnel.

---

### Q1.3 — En quoi est-ce différent d'un moteur de recherche Google ou d'une recherche Ctrl+F dans le PDF ?

**Réponse :**
- **Ctrl+F** : correspondance textuelle exacte, pas de synonymes ni de reformulations.
- **Google** : résultats web non garantis, pas limités au texte officiel.
- **Notre RAG** : recherche **sémantique** dans le corpus **officiel indexé**, puis réponse **synthétisée et citée** avec lien vers la page PDF.

---

### Q1.4 — Qui sont les utilisateurs visés ?

**Réponse :** Citoyens, étudiants en droit, juristes, agents administratifs, chercheurs — toute personne souhaitant consulter le Code de la Famille sans parcourir manuellement 852 articles.

---

### Q1.5 — Le projet répond-il au cahier des charges ISI ?

**Réponse :** Oui. Le cahier impose **6 services REST** distincts ; nous exposons :
`POST /api/extract`, `/segment`, `/vectorize`, `/index`, `/search`, `/chat`.  
L'audit automatisé (`scripts/test_conformite.py`) valide **6/6 endpoints** et **12/12 fichiers** requis.

---

### Q1.6 — Quelle est la contribution originale de votre équipe ?

**Réponse :** L'intégration bout-en-bout d'un pipeline RAG **domain-specific** sur un corpus juridique sénégalais : extracteur PDF adapté à la structure du Code, index vectoriel multilingue, interface chat + visionneuse PDF, déploiement Docker reproductible, et documentation complète (README, architecture arc42/C4, présentation).

---

### Q1.7 — Combien de temps a pris le développement ?

**Réponse :** *(Adapter selon votre vécu.)* Le projet s'est étalé sur le semestre DITI5, avec des phases distinctes : extraction PDF, pipeline RAG, API FastAPI, frontend React, conteneurisation Docker, tests et documentation.

---

## 2. RAG et intelligence artificielle

### Q2.1 — Qu'est-ce que le RAG (Retrieval-Augmented Generation) ?

**Réponse :** Le RAG combine deux étapes :
1. **Retrieval** — retrouver les passages pertinents dans une base documentaire ;
2. **Augmented Generation** — enrichir le prompt du LLM avec ces passages avant génération.

Le LLM ne « connaît » pas la loi par cœur : on lui **fournit le contexte** au moment de la question.

---

### Q2.2 — Pourquoi ne pas utiliser ChatGPT ou Claude directement, sans RAG ?

**Réponse :** Un LLM seul peut **inventer** des articles ou citer des dispositions obsolètes ou étrangères. Le RAG **ancre** la réponse dans le PDF officiel indexé. C'est la différence entre un chatbot généraliste et un assistant **document-grounded**.

---

### Q2.3 — Le système « apprend-il » ou s'améliore-t-il avec l'usage ?

**Réponse :** Non, pas dans la version actuelle. Le corpus et l'index sont **statiques** après ingestion. Il n'y a pas de fine-tuning ni de feedback loop. Une évolution possible : ré-ingestion périodique ou apprentissage à partir des retours utilisateurs.

---

### Q2.4 — Utilisez-vous du fine-tuning ou du prompt engineering ?

**Réponse :** **Prompt engineering** uniquement : un `SYSTEM_PROMPT` strict (citations obligatoires, pas d'invention, réponse en français) et un template utilisateur avec les articles formatés. Pas de fine-tuning du modèle d'embedding ni du LLM.

---

### Q2.5 — Quelle est la différence entre recherche sémantique et recherche par mots-clés (BM25) ?

**Réponse :**
- **BM25** : score basé sur la fréquence des termes exacts.
- **Sémantique (embeddings)** : capture le **sens** — « âge minimum pour se marier » retrouve l'Art. 111 même sans les mots exacts du texte legal.

Nous utilisons la recherche vectorielle (cosinus sur embeddings e5-large).

---

### Q2.6 — Avez-vous comparé RAG à d'autres approches (Graph RAG, agents, fine-tuning) ?

**Réponse :** Non formellement dans ce projet académique. Le RAG classique dense retrieval + LLM est le **bon compromis** pour un corpus unique, structuré et de taille modérée (852 articles). Graph RAG serait pertinent pour des relations complexes entre articles ; les agents pour des workflows multi-étapes.

---

## 3. Architecture et les 6 services REST

### Q3.1 — Décrivez l'architecture en une phrase.

**Réponse :** Deux conteneurs Docker — **frontend React/Nginx** (port 8080) et **backend FastAPI** (port 8000) — orchestrant un pipeline RAG en 6 services REST, avec ChromaDB pour la recherche vectorielle et Claude pour la génération.

---

### Q3.2 — Pourquoi 6 services séparés et pas un seul endpoint `/chat` ?

**Réponse :** Le cahier des charges ISI exige la **modularité** et la **testabilité** de chaque étape. Séparer extraction, segmentation, vectorisation, indexation, recherche et réponse permet de :
- tester chaque composant indépendamment ;
- ré-ingérer sans tout refaire ;
- réutiliser `/api/search` sans appeler le LLM (économie, latence).

---

### Q3.3 — Que fait chaque service concrètement ?

| Service | Entrée | Sortie |
|---------|--------|--------|
| 1. Extraction | PDF | `articles.json` (852 articles structurés) |
| 2. Segmentation | Articles | `chunks.json` (fragments textuels) |
| 3. Vectorisation | Chunks | Chunks + vecteurs 1024 dim |
| 4. Indexation | Chunks vectorisés | Collection ChromaDB |
| 5. Recherche | Question | Top-K articles + scores |
| 6. Réponse | Question | Réponse LLM + sources PDF |

---

### Q3.4 — Pourquoi séparer frontend et backend ?

**Réponse :**
- **Découplage** UI / logique métier ;
- **Testabilité** : Swagger, scripts CLI sans interface ;
- **Proxy Nginx** : un seul point d'entrée utilisateur (`:8080`) pour API et PDF ;
- **Évolutivité** : remplacer le frontend sans toucher au backend.

---

### Q3.5 — Comment les services communniquent-ils entre eux ?

**Réponse :** En interne : imports Python (`src/rag.py` singletons). En externe : **REST JSON** via FastAPI. Les fichiers intermédiaires (`articles.json`, `chunks.json`) servent de cache entre les étapes offline.

---

### Q3.6 — Où est la documentation de l'API ?

**Réponse :** Swagger UI interactive : **http://localhost:8000/docs**  
Schémas Pydantic dans `src/api/schemas.py`, spec OpenAPI auto-générée par FastAPI.

---

### Q3.7 — Pourquoi FastAPI et pas Flask ou Django ?

**Réponse :** FastAPI offre validation **Pydantic** native, documentation OpenAPI automatique, performance ASGI, et typage Python — idéal pour une API REST modulaire avec 6 endpoints typés.

---

## 4. Extraction, segmentation et corpus

### Q4.1 — Comment extrayez-vous le texte du PDF ?

**Réponse :** **PyMuPDF (`fitz`)** lit le PDF page par page. Des **expressions régulières** détectent les marqueurs structurels : `Article N`, `LIVRE`, `CHAPITRE`, `SECTION`, etc. Chaque article est structuré en JSON avec : `id_article`, `titre`, `texte`, `page`, `livre`, `chapitre`.

---

### Q4.2 — L'extraction est-elle parfaite à 100 % ?

**Réponse :** Non. L'extraction heuristique (regex) peut manquer des cas limites (articles atypiques, mise en page complexe). Nous avons **852 articles** extraits et validés empiriquement sur les questions tests. Une amélioration possible : validation manuelle ou modèle de layout (LayoutLM).

---

### Q4.3 — Pourquoi 852 articles et 852 chunks ?

**Réponse :** Dans notre corpus, la plupart des articles sont **suffisamment courts** pour tenir en un seul chunk (< 500 tokens). La segmentation ne decoupe que les articles longs, avec un **overlap de 80 tokens** pour ne pas couper une idée juridique.

---

### Q4.4 — Qu'est-ce que le chunking et pourquoi est-il nécessaire ?

**Réponse :** Les LLM et les embedders ont une **fenêtre de contexte limitée**. Découper le texte en chunks permet d'indexer des unités de taille homogène. Paramètres : `MAX_CHUNK_TOKENS=500`, `OVERLAP_TOKENS=80` (`src/config.py`).

---

### Q4.5 — Peut-on indexer un autre document juridique ?

**Réponse :** Oui, architecture **générique** : remplacer `CODE-DE-LA-FAMILLE.pdf`, relancer `scripts/ingest.py --reset`. L'extracteur peut nécessiter des ajustements si la structure du PDF diffère (autre code, autre pays).

---

### Q4.6 — Que se passe-t-il si le PDF est modifié (nouvelle loi) ?

**Réponse :** Ré-extraction + ré-ingestion : `FORCE_REINGEST=1` dans Docker ou `python scripts/ingest.py --reset`. L'index ChromaDB est reconstruit. Pas de mise à jour automatique dans la version actuelle.

---

## 5. Embeddings, ChromaDB et recherche

### Q5.1 — Pourquoi le modèle `intfloat/multilingual-e5-large` ?

**Réponse :**
- Recommandé par le **cahier des charges** ;
- Optimisé **multilingue** (français) ;
- **1024 dimensions**, bon compromis qualité / performance ;
- Convention E5 : préfixe `query:` pour les questions, `passage:` pour les documents.

---

### Q5.2 — Pourquoi ChromaDB et pas Pinecone, Weaviate ou FAISS ?

**Réponse :**
| Solution | Avantage projet | Limite |
|----------|-----------------|--------|
| **ChromaDB** | Embarqué, persistant, zéro infra cloud | Scalabilité horizontale limitée |
| Pinecone | Scalable cloud | Coût, dépendance réseau |
| FAISS | Très rapide | Pas de métadonnées riches nativement |

ChromaDB convient à un **déploiement local reproductible** (Docker, volume nommé).

---

### Q5.3 — Comment calculez-vous le score de pertinence ?

**Réponse :** ChromaDB retourne une **distance cosinus** ; nous convertissons en score : `score = 1 - distance` (0 à 1, plus haut = plus pertinent). Exemple : Art. 111 pour « âge du mariage » → score **~0,86**.

---

### Q5.4 — Qu'est-ce que le top-K et pourquoi K=4 par défaut ?

**Réponse :** Top-K = les **K articles** les plus similaires à la question. K=4 par défaut (`TOP_K_DEFAULT`) : assez de contexte pour le LLM sans saturer le prompt. Configurable par requête (`top_k` de 1 à 10).

---

### Q5.5 — Que se passe-t-il si aucun article n'est pertinent ?

**Réponse :** Si ChromaDB ne retourne rien de suffisamment proche, le service Réponse renvoie un message explicite : *« Je n'ai trouvé aucun article pertinent… »* avec `modele: "aucun"`. Le LLM n'est pas appelé.

---

### Q5.6 — Pourquoi un volume Docker nommé pour ChromaDB (pas un bind mount) ?

**Réponse :** ChromaDB sur **bind mount Windows → Linux** (Docker) provoque des incompatibilités de fichiers SQLite. Le volume nommé `chroma_data` garantit la persistance **dans l'environnement Linux du conteneur**.

---

### Q5.7 — Peut-on changer de modèle d'embedding après indexation ?

**Réponse :** Non sans **ré-indexation complète**. Les vecteurs existants ne sont pas compatibles avec un autre modèle (dimension, espace vectoriel différents). Il faut `ingest.py --reset` avec le nouveau `EMBEDDING_MODEL`.

---

## 6. LLM, prompts et anti-hallucination

### Q6.1 — Pourquoi Claude (Anthropic) et pas GPT ou un modèle open source ?

**Réponse :** Claude Sonnet 4 offre une **excellente qualité rédactionnelle en français** et respecte bien les consignes de prompt. OpenAI est supporté en alternative (`OPENAI_API_KEY`). Un modèle open source local (Llama, Mistral) serait possible mais exigerait plus de ressources GPU.

---

### Q6.2 — Comment limitez-vous les hallucinations juridiques ?

**Réponse :** Quatre niveaux :
1. **Retrieval contraint** — seuls les top-K articles indexés entrent dans le prompt ;
2. **Prompt système strict** — « Répondez UNIQUEMENT sur la base des articles fournis », « N'inventez aucune information » ;
3. **Température 0,2** — faible créativité ;
4. **Vérification utilisateur** — sources cliquables vers le PDF officiel.

---

### Q6.3 — Montrez le prompt système utilisé.

**Réponse :** *(Montrer `src/reponse/prompts.py` ou citer)*  
Le LLM est instruit d'être un expert du Code de la Famille sénégalais, de citer systématiquement numéro et titre d'article, et de dire explicitement si la réponse n'est pas dans les articles fournis.

---

### Q6.4 — Que signifie le mode « retrieval-only » ?

**Réponse :** Si **aucune clé API** Claude/OpenAI n'est configurée, le système affiche directement les articles retrouvés (extrait textuel) sans reformulation LLM. Le chatbot reste **fonctionnel** pour la recherche ; `modele: "retrieval-only"` apparaît dans la réponse.

---

### Q6.5 — Les questions des utilisateurs sont-elles envoyées à des tiers ?

**Réponse :** Oui, si le LLM est actif : la question + le contexte (extraits d'articles) sont envoyés à **l'API Anthropic** (Claude). Les clés API restent côté serveur (`.env`, jamais commitées). Pas de stockage persistant des conversations (historique en `sessionStorage` navigateur uniquement).

---

### Q6.6 — Combien coûte une requête Claude ?

**Réponse :** Variable selon la longueur du prompt et de la réponse. Pour un prototype académique avec volume faible, le coût reste marginal. En production, on pourrait limiter `top_k`, cacher les réponses fréquentes, ou basculer sur un modèle local.

---

### Q6.7 — Pourquoi température 0,2 et pas 0 ?

**Réponse :** Température 0 = réponses très déterministes mais parfois rigides. **0,2** laisse une légère variabilité de formulation tout en restant fidèle au contexte. Pour du juridique, on évite les valeurs > 0,5.

---

## 7. Interface utilisateur et expérience

### Q7.1 — Quelles technologies pour le frontend ?

**Réponse :** **React 19** + **Vite 6** pour l'UI ; **react-markdown** pour les réponses ; **react-pdf / PDF.js** pour la visionneuse ; **Nginx** en production (build statique + reverse proxy).

---

### Q7.2 — Pourquoi le port 8080 et pas 5173 ?

**Réponse :** Sous **Windows + WSL**, le port 5173 (défaut Vite) entre en conflit avec `wslrelay` en IPv6 — `localhost` timeout. Le port **8080** évite ce conflit en production Docker.

---

### Q7.3 — Comment fonctionne la visionneuse PDF ?

**Réponse :** Clic sur une source → ouverture du panneau PDF à la **page exacte** (`/documents/CODE-DE-LA-FAMILLE.pdf#page=N`). Navigation page par page. Le worker PDF.js est intégré au bundle JS pour fiabilité sous Nginx.

---

### Q7.4 — L'historique de conversation est-il sauvegardé ?

**Réponse :** Uniquement dans **`sessionStorage`** du navigateur (session courante). Pas de base de données utilisateurs. Fermer l'onglet efface l'historique.

---

### Q7.5 — Le site est-il responsive (mobile) ?

**Réponse :** Oui, layout adaptatif : panneau PDF **latéral** sur grand écran, **empilé** sur mobile (`App.css`).

---

### Q7.6 — Pourquoi pas une application mobile native ?

**Réponse :** Hors périmètre académique. L'interface web responsive couvre desktop et mobile via navigateur. Une PWA ou app React Native serait une évolution.

---

## 8. Docker, déploiement et exploitation

### Q8.1 — Comment démarrer le projet ?

**Réponse :**
```powershell
copy .env.example .env   # configurer ANTHROPIC_API_KEY
docker compose up -d
```
Frontend : **http://localhost:8080** | API : **http://localhost:8000/docs**

---

### Q8.2 — Pourquoi le premier démarrage est-il long (10–20 min) ?

**Réponse :** Première exécution : téléchargement du modèle **e5-large** (~2 Go via HuggingFace) + extraction PDF + vectorisation + indexation de 852 chunks. Les démarrages suivants réutilisent les volumes Docker (`chroma_data`, `hf_cache`).

---

### Q8.3 — Que contiennent les volumes Docker ?

| Volume | Contenu |
|--------|---------|
| `chroma_data` | Index ChromaDB (852 vecteurs) |
| `hf_cache` | Modèle sentence-transformers téléchargé |
| Bind `data/processed` | `articles.json`, `chunks.json` |

---

### Q8.4 — Comment forcer une ré-indexation ?

**Réponse :**
```powershell
docker compose down
docker volume rm rag-code-famille_chroma_data
docker compose up -d
```
Ou `FORCE_REINGEST=1` dans `docker-compose.yml`.

---

### Q8.5 — Le projet tourne-t-il sans GPU ?

**Réponse :** Oui. **PyTorch CPU-only** dans le Dockerfile. La vectorisation est plus lente qu'avec GPU mais suffisante pour un prototype et un corpus de 852 chunks.

---

### Q8.6 — Comment monitorer la santé du système ?

**Réponse :**
- `GET /health` → `{status: "ok", services: 6}`
- `docker compose ps` → backend **healthy**
- `docker compose logs -f backend`

---

### Q8.7 — Peut-on déployer en production (cloud) ?

**Réponse :** Oui, avec adaptations : HTTPS (Traefik/Caddy), secrets manager, CORS restreint, authentification, scaling du backend, base vectorielle managée (Pinecone/Weaviate) si le trafic augmente.

---

## 9. Tests, résultats et métriques

### Q9.1 — Quels tests avez-vous réalisés ?

**Réponse :**
| Script | Couverture |
|--------|------------|
| `test_conformite.py` | 6 endpoints REST, 12 fichiers requis |
| `test_frontend.py` | 3 scénarios chat + PDF via proxy |
| `chat.py` / `search.py` | Tests CLI manuels |

---

### Q9.2 — Quels résultats de pertinence obtenez-vous ?

**Réponse :**

| Question | Article top-1 | Score |
|----------|---------------|-------|
| Conditions d'âge pour se marier | Art. 111 | ~0,86 |
| Causes du divorce | Art. 166 | ~0,85 |
| Adoption plénière | Art. 539 | ~0,86 |

Scores cosinus > 0,84 = **bonne adéquation sémantique**.

---

### Q9.3 — Avez-vous des métriques RAGAS ou BLEU ?

**Réponse :** Non dans cette version. Évaluation **empirique** sur questions juridiques représentatives + audit de conformité. Perspective : benchmark RAGAS (faithfulness, answer relevancy) sur un jeu de Q/R annoté.

---

### Q9.4 — Comment validez-vous qu'une réponse est juridiquement correcte ?

**Réponse :** Triple vérification :
1. Score de retrieval élevé sur le bon article ;
2. Citation explicite dans la réponse LLM ;
3. **Vérification humaine** possible via le PDF source (page exacte).

Pas de validation automatique par un juriste dans le système.

---

### Q9.5 — Que se passe-t-il si Claude est indisponible (panne API) ?

**Réponse :** Erreur HTTP **503** avec message explicite, ou bascule possible en **retrieval-only** si la clé est absente (pas en cas de panne réseau avec clé valide). Plan B démo : `scripts/chat.py` ou captures d'écran.

---

## 10. Sécurité, confidentialité et éthique

### Q10.1 — Où sont stockées les clés API ?

**Réponse :** Fichier **`.env`** à la racine, **exclu de Git** (`.gitignore`). Injecté dans le conteneur via `env_file` dans `docker-compose.yml`. Jamais exposé côté frontend.

---

### Q10.2 — Y a-t-il une authentification des utilisateurs ?

**Réponse :** **Non** — hors périmètre académique. L'API est ouverte sur le réseau local. En production : OAuth2, API keys, ou VPN.

---

### Q10.3 — CORS est-il sécurisé ?

**Réponse :** Actuellement `allow_origins=["*"]` — acceptable en **dev local**. En production : restreindre au domaine frontend uniquement.

---

### Q10.4 — Les données utilisateur sont-elles collectées ?

**Réponse :** **Non.** Pas de compte, pas de logs de questions persistants côté serveur. Historique chat = `sessionStorage` navigateur uniquement.

---

### Q10.5 — Quels risques éthiques identifiez-vous ?

**Réponse :**
| Risque | Mitigation |
|--------|------------|
| Hallucination juridique | RAG + prompt strict + sources PDF |
| Sur-confiance de l'utilisateur | Disclaimer : pas un avis juridique |
| Biais du corpus | Limité au PDF fourni, pas d'interprétation jurisprudentielle |
| Fuite de données via API LLM | Clés serveur-side, pas de PII requis |

---

### Q10.6 — Respect du RGPD / protection des données ?

**Réponse :** Peu de données personnelles collectées (aucune par défaut). Si déployé publiquement : politique de confidentialité, consentement, durée de rétention, DPA avec Anthropic si données sensibles.

---

## 11. Aspects juridiques et métier

### Q11.1 — Votre système donne-t-il un conseil juridique ?

**Réponse :** **Non.** C'est un **outil d'aide à la consultation** du texte legal. Seul un avocat ou un professionnel habilité peut conseiller. Le système **informe** et **cite** ; il n'**interprète** pas à la place de l'utilisateur.

---

### Q11.2 — Le Code indexé est-il la version officielle et à jour ?

**Réponse :** Le système indexe le PDF **`CODE-DE-LA-FAMILLE.pdf`** fourni au projet. Toute modification législative ultérieure nécessite une **mise à jour manuelle** du PDF et une ré-ingestion.

---

### Q11.3 — Le système gère-t-il le droit coutumier ou seulement le code écrit ?

**Réponse :** Uniquement le **texte écrit** du PDF indexé. Le droit coutumier, la jurisprudence et les circulaires administratives ne sont **pas** dans le corpus.

---

### Q11.4 — Peut-on poser des questions en wolof ?

**Réponse :** Le modèle e5-large est **multilingue**, donc une question en wolof pourrait partiellement fonctionner. Les réponses LLM sont configurées en **français**. Le support wolof explicite serait une évolution (corpus bilingue, prompts adaptés).

---

### Q11.5 — Comment gérez-vous les questions ambiguës ou hors sujet ?

**Réponse :** La recherche vectorielle retourne les articles **les plus proches sémantiquement**, même si la question est vague. Le prompt LLM demande de signaler si la réponse n'est pas dans les articles. Questions totalement hors corpus → message « aucun article pertinent ».

---

### Q11.6 — Exemple concret : que répond le système sur l'âge du mariage ?

**Réponse :** Il retrouve l'**Art. 111 — Sexe et âge** (page 22, score ~0,86) et génère une réponse citant les conditions d'âge (18 ans, dérogations possibles à 16 ans selon le texte). L'utilisateur peut cliquer et lire l'article exact dans le PDF.

---

## 12. Comparaisons et choix technologiques

### Q12.1 — Pourquoi Python et pas Java ou Node.js pour le backend ?

**Réponse :** Écosystème **IA/ML mature** : PyMuPDF, sentence-transformers, ChromaDB, anthropic SDK, FastAPI. Python est le standard de facto pour les pipelines RAG.

---

### Q12.2 — Pourquoi React et pas Vue ou Angular ?

**Réponse :** React : écosystème riche (react-pdf, react-markdown), courbe d'apprentissage raisonnable, Vite pour le build rapide. Choix pragmatique pour une SPA légère.

---

### Q12.3 — LangChain ou LlamaIndex — pourquoi ne pas les utiliser ?

**Réponse :** Nous avons implémenté le pipeline **manuellement** pour :
- respecter le cahier des charges (6 services explicites) ;
- maîtriser chaque étape ;
- éviter la « boîte noire » d'un framework.

LangChain/LlamaIndex accéléreraient le prototypage mais abstraient la logique.

---

### Q12.4 — e5-large vs e5-base vs OpenAI embeddings ?

**Réponse :**
| Modèle | Dim | Qualité FR | Coût |
|--------|-----|------------|------|
| e5-base | 768 | Bonne | Gratuit local |
| **e5-large** | 1024 | **Meilleure** | Gratuit local |
| OpenAI ada-002 | 1536 | Très bonne | Payant API |

e5-large = recommandation cahier des charges + pas de dépendance API pour l'embedding.

---

### Q12.5 — Pourquoi pas Elasticsearch ou Solr pour la recherche ?

**Réponse :** Elasticsearch excelle en **BM25** full-text. Notre besoin est **sémantique** (embeddings denses). ChromaDB est optimisé pour la similarité vectorielle avec métadonnées — plus adapté au RAG.

---

## 13. Limites, risques et perspectives

### Q13.1 — Quelles sont les principales limites du projet ?

**Réponse :**
1. Corpus **statique** (un seul PDF) ;
2. Pas d'authentification ;
3. Dépendance **API Claude** (coût, réseau) ;
4. Extraction PDF **heuristique** (pas 100 % parfaite) ;
5. Pas d'évaluation quantitative formalisée (RAGAS) ;
6. Réponses en **français** uniquement ;
7. Pas de prise en compte jurisprudence / droit coutumier.

---

### Q13.2 — Quelles perspectives d'évolution proposez-vous ?

**Réponse :**
- Authentification et journalisation ;
- Mise à jour automatique du corpus ;
- Benchmark RAGAS + jeu de test annoté par un juriste ;
- Support **wolof** ;
- Modèle LLM **local** (Llama, Mistral) pour souveraineté des données ;
- Déploiement **cloud HTTPS** ;
- Extension à d'autres codes (travail, pénal).

---

### Q13.3 — Le projet est-il scalable à des milliers d'utilisateurs ?

**Réponse :** Pas en l'état (ChromaDB embarqué, pas de load balancing). Scalabilité possible : backend stateless + ChromaDB/Pinecone cluster + cache Redis des réponses fréquentes + CDN pour le frontend.

---

### Q13.4 — Quelle dette technique acceptez-vous ?

**Réponse :** CORS ouvert, pas de tests unitaires exhaustifs, bundle frontend ~2 Mo (PDF.js inline), pas de cache LLM. Acceptable pour un **prototype académique robuste** ; à traiter avant une mise en production.

---

## 14. Questions pièges et réponses défensives

### Q14.1 — « Votre système peut mentir ou inventer une loi — comment le garantissez-vous ? »

**Réponse :** Nous ne garantissons pas une infailibilité à 100 %. Nous **réduisons le risque** par le RAG (contexte contraint), le prompt anti-hallucination, et surtout la **vérifiabilité** : chaque réponse pointe vers le PDF officiel. L'utilisateur reste juge ultime. C'est une aide, pas une autorité.

---

### Q14.2 — « ChatGPT fait déjà ça — pourquoi votre projet ? »

**Réponse :** ChatGPT n'est **pas ancré** dans le Code de la Famille sénégalais officiel, peut halluciner des articles, et ne fournit pas de lien page PDF vérifiable. Notre système est **domain-specific**, **sourcé** et **déployable localement** avec un corpus maîtrisé.

---

### Q14.3 — « Vous n'avez pas de GPU — est-ce vraiment de l'IA ? »

**Réponse :** Oui. L'IA ici = **embeddings neuronaux** (transformers) + **LLM génératif** (Claude via API). Le GPU accélère l'inférence locale ; notre architecture délègue le LLM à l'API cloud et vectorise en CPU — choix pragmatique pour un prototype.

---

### Q14.4 — « 852 chunks seulement — ce n'est pas trop petit pour du RAG ? »

**Réponse :** Non. Le RAG fonctionne sur des corpus de **taille variable**. 852 articles juridiques denses suffisent pour démontrer la pertinence (scores > 0,84). Un corpus plus large (codes multiples) nécessiterait surtout plus de **capacité de retrieval**, pas un changement d'approche.

---

### Q14.5 — « Et si le jury pose une question que vous n'avez pas testée ? »

**Réponse :** Nous proposons de la **tester en direct** sur http://localhost:8080. Le système est conçu pour toute question en langage naturel — la pertinence dépend de la proximité sémantique avec le corpus. Si hors sujet, le système l'indique.

---

### Q14.6 — « Qui a fait quoi dans l'équipe ? »

**Réponse :** *(À personnaliser par l'équipe.)* Exemple de répartition :
- **Backend / RAG / API** : [nom]
- **Frontend / UX / PDF** : [nom]
- **Docker / tests / documentation** : [nom]

Travail collaboratif sur l'architecture et les revues croisées.

---

### Q14.7 — « Montrez-moi le code du service de recherche. »

**Réponse :** Ouvrir `src/recherche/service.py` : la question est encodée (`query: …`), ChromaDB retourne top-K avec métadonnées, score = `1 - distance_cosinus`. Démontrer aussi Swagger `POST /api/search`.

---

### Q14.8 — « Que se passe-t-il si je coupe Internet pendant la démo ? »

**Réponse :** La **recherche vectorielle** fonctionne offline (ChromaDB local). La **génération Claude** nécessite Internet. Fallback : mode retrieval-only (si clé absente) ou `scripts/search.py` / `scripts/chat.py` en CLI, ou captures d'écran préparées.

---

## Annexe — Réponses courtes (flash cards)

| Question | Réponse en une phrase |
|----------|---------------------|
| C'est quoi le RAG ? | Retrouver des articles pertinents, puis générer une réponse avec le LLM. |
| Combien d'articles ? | 852, indexés dans ChromaDB. |
| Quel embedding ? | multilingual-e5-large, 1024 dim. |
| Quel LLM ? | Claude Sonnet 4 (OpenAI en alternative). |
| 6 services ? | extract, segment, vectorize, index, search, chat. |
| URL démo ? | http://localhost:8080 |
| Conseil juridique ? | Non — aide à la consultation. |
| Anti-hallucination ? | RAG + prompt strict + sources PDF. |
| Docker ? | `docker compose up -d` |
| Tests OK ? | 6/6 endpoints, 3/3 scénarios frontend. |

---

## Documents complémentaires

| Document | Lien |
|----------|------|
| Installation | [README.md](../README.md) |
| Architecture | [architecture.md](architecture.md) |
| Présentation slides | [presentation.md](presentation.md) · [presentation.pptx](presentation.pptx) |
| Glossaire | [glossaire.md](glossaire.md) |

---

*Thierno Maadjou SOW · Ahmadou Macka DIALLO · Youssou NDIAYE — DITI5 IA Appliquée — ISI — Juin 2026*
