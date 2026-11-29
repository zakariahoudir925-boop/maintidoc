# -*- coding: utf-8 -*-
"""Configuration centralisée du pipeline MaintiDoc (Livrable 2)."""
import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
CORPUS_DIR = ROOT_DIR / "corpus"
INVENTAIRE_PATH = CORPUS_DIR / "inventaire.csv"
DATA_DIR = ROOT_DIR / "data"
QDRANT_LOCAL_PATH = DATA_DIR / "qdrant_db"
EXTRACTED_IMAGES_DIR = DATA_DIR / "extracted_images"
RESULTS_DIR = ROOT_DIR / "results"
EVAL_DIR = ROOT_DIR / "eval"

# Qdrant : URL serveur Docker (http://localhost:6333) ou mode local embarqué si vide
QDRANT_URL = os.getenv("MAINTIDOC_QDRANT_URL", "")
TEXT_COLLECTION = "maintidoc_text"
VISUAL_COLLECTION = "maintidoc_visual"

# Modèles d'embeddings (surchargeables par variables d'environnement ; BGE-M3 activable sur GPU)
TEXT_EMBED_MODEL = os.getenv("MAINTIDOC_TEXT_MODEL", "intfloat/multilingual-e5-small")
TEXT_EMBED_ALT_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# Encodeur texte-image multilingue compatible CLIP
CLIP_TEXT_MODEL = os.getenv("MAINTIDOC_CLIP_TEXT_MODEL", "sentence-transformers/clip-ViT-B-32-multilingual-v1")
CLIP_IMAGE_MODEL = os.getenv("MAINTIDOC_CLIP_IMAGE_MODEL", "sentence-transformers/clip-ViT-B-32")

# OCR local retenu après benchmark (rapidocr | easyocr)
OCR_ENGINE = os.getenv("MAINTIDOC_OCR_ENGINE", "rapidocr")
OCR_DPI = 200
SCAN_CHAR_THRESHOLD = 40

# Découpage & RRF
CHUNK_SIZE = 550
CHUNK_OVERLAP = 90
RRF_K = 60
