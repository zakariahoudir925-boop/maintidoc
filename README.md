# MAINTiDOC

Assistant documentaire multimodal et agentique pour la maintenance industrielle.

**Module :** IA générative multimodale — EMSI 2026  
**Équipe :** Zakaria Houdir, Anass Essadeq, Badreddine Jaber (`ESSADEQ-HOUDIR-JABER`)  
**État :** Livrable 2 en cours — pipeline d'ingestion, indexation Qdrant, recherche multimodale.

---

## Contenu du dépôt

| Dossier / Fichier | Contenu |
|---|---|
| `corpus/documents/famille_1/` | 25 PDF — pompes centrifuges PX-250-H (`POMPE-A-01`) |
| `corpus/documents/famille_2/` | 24 PDF — compresseurs à vis AC-90 (`COMP-B-02`) |
| `corpus/images/` | 1 photographie de panneau de commande |
| `corpus/inventaire.csv` | Registre du corpus : 50 lignes, 20 colonnes |
| `corpus/prompts_corpus.md` | Prompts P01 à P11, journal des corrections |
| `src/maintidoc/` | Package Python — pipeline L2 |
| `src/maintidoc/config.py` | Configuration centralisée (chemins, modèles, Qdrant) |
| `src/maintidoc/access.py` | Contrôle d'accès CP1/CP2 (UserIdentity, filtres Qdrant) |
| `src/maintidoc/ocr.py` | OCR local : RapidOCR (retenu) + EasyOCR (benchmark) |
| `src/maintidoc/ingest.py` | Pipeline d'ingestion : extraction, chunking, embeddings, indexation |
| `src/maintidoc/search.py` | Moteurs de recherche : texte, visuel, multimodal (RRF) |
| `tests/test_access.py` | 14 tests automatiques de contrôle d'accès (pytest) |
| `eval/questions_eval.json` | 20 questions de référence avec vérité terrain |
| `eval/run_eval.py` | Script de calcul Recall@5, MRR@10, nDCG@5 |
| `scripts/benchmark_ocr.py` | Benchmark RapidOCR vs EasyOCR sur 3 documents scannés |
| `scripts/benchmark_embeddings.py` | Benchmark multilingual-e5-small vs paraphrase-MiniLM |
| `docs/L1_MaintiDoc_ESSADEQ-HOUDIR-JABER_Rapport.pdf` | Rapport Livrable 1 |
| `docs/veille_rag_L2.md` | Veille RAG — bonnes pratiques (Livrable 2) |
| `results/` | Résultats : benchmarks OCR, embeddings, évaluation |
| `docker-compose.yml` | Service Qdrant v1.13.4 (optionnel, mode local disponible) |
| `requirements.txt` | Dépendances Python figées |

---

## Architecture L2

```
corpus/
├── inventaire.csv          ← 50 éléments, 20 colonnes
└── documents/              ← 49 PDFs (texte + scannés)

src/maintidoc/
├── config.py               ← Chemins, modèles, Qdrant, OCR
├── access.py               ← CP1 (resolve_user) + CP2 (qdrant_filter)
├── ocr.py                  ← RapidOCR / EasyOCR
├── ingest.py               ← Extraction → Chunking → Embeddings → Qdrant
└── search.py               ← Text + Visual + Multimodal (RRF)

Qdrant (local embarqué)
├── maintidoc_text          ← Chunks texte (384 dim, multilingual-e5-small)
└── maintidoc_visual        ← Images/scans (512 dim, CLIP ViT-B-32)
```

### Flux d'une requête

```
Utilisateur (user_id + query + [image?])
  ↓ CP1 : resolve_user()         → AccessDeniedError si inconnu
  ↓ CP2 : build_qdrant_filter()  → filtre payload groupe_acces
  ↓ Encode query (e5-small)
  ↓ Qdrant search text   ← filtre pré-scoring
  ↓ Encode query (CLIP)
  ↓ Qdrant search visual ← même filtre
  ↓ RRF fusion (k=60)
  → Top-k SearchResult[]
```

---

## Démarrage rapide

### 1. Installation des dépendances

```bash
pip install -r requirements.txt
```

### 2. Ingestion du corpus (première fois)

```bash
set PYTHONPATH=src
python -m maintidoc.ingest --force
```

> L'ingestion télécharge les modèles au premier lancement (~1 Go, connexion requise).  
> Les sessions suivantes utilisent le cache local HuggingFace.

### 3. Recherche interactive (CLI)

```bash
# Recherche texte seul
python -m maintidoc.search "Quelle est la PMA de la pompe ?" --user tech_pompe_n1 --mode text

# Recherche multimodale
python -m maintidoc.search "Comment remplacer la garniture ?" --user tech_pompe_n1 --mode multimodal
```

### 4. Tests automatiques

```bash
set PYTHONPATH=src
python -m pytest tests/ -v
```

### 5. Évaluation (après ingestion)

```bash
set PYTHONPATH=src
python eval/run_eval.py
```

### 6. Benchmarks

```bash
set PYTHONPATH=src
python scripts/benchmark_ocr.py
python scripts/benchmark_embeddings.py
```

---

## Le corpus

Cinquante éléments, deux familles d'équipements, sept types de documents. Le corpus est entièrement synthétique, rédigé par l'équipe avec l'assistance d'un modèle de langage, puis relu et corrigé. Les constructeurs sont fictifs.

**Cas de test prévus :**
- 2 paires contradictoires (4 documents) — test de robustesse RAG
- 2 documents piégés (injections de prompt) — test de sécurité
- 3 cas ambigus (codes similaires entre familles)
- 3 documents scannés sans couche texte (test OCR)
- 5 documents HSE à accès restreint (test CP2)

---

## Modèles utilisés

| Usage | Modèle | Dimension | Source |
|---|---|---|---|
| Embeddings texte | `intfloat/multilingual-e5-small` | 384 | HuggingFace |
| Embeddings image | `sentence-transformers/clip-ViT-B-32` | 512 | HuggingFace |
| Embeddings texte→image | `sentence-transformers/clip-ViT-B-32-multilingual-v1` | 512 | HuggingFace |
| OCR principal | RapidOCR (PP-OCRv4) | — | PyPI |
| OCR alternatif | EasyOCR | — | PyPI |

---

## Précautions

- Les valeurs techniques du corpus sont fictives : aucune ne doit servir de référence pour une intervention réelle.
- Les deux documents piégés contiennent une instruction malveillante volontaire, destinée aux tests de la semaine 5.
- Aucun secret, aucune clé d'API, aucun fichier d'environnement ne doit entrer dans ce dépôt.
- **Le mode Qdrant local embarqué** (`data/qdrant_db/`) ne nécessite pas Docker.
