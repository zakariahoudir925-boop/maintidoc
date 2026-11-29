# -*- coding: utf-8 -*-
"""
Pipeline d'ingestion MaintiDoc — Livrable 2.

Étapes :
  1. Lecture de l'inventaire CSV
  2. Extraction de texte (PyMuPDF) + OCR si page scannée
  3. Découpage en chunks (taille 550, overlap 90)
  4. Extraction et sauvegarde des images embarquées
  5. Calcul des embeddings texte (multilingual-e5-small, 384 dim)
  6. Calcul des embeddings image (CLIP ViT-B-32, 512 dim)
  7. Indexation dans Qdrant (mode local embarqué) :
       - collection maintidoc_text   (vecteurs 384-dim)
       - collection maintidoc_visual (vecteurs 512-dim)
"""

import sys
import os
import json
import uuid
import time
from pathlib import Path

# ── Ajout du dossier src/ au path pour imports locaux ──────────────────────
_SRC = Path(__file__).resolve().parents[2]
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

import numpy as np
import pandas as pd
from PIL import Image

import pymupdf  # PyMuPDF ≥ 2.x  (ancien alias fitz)

from qdrant_client import QdrantClient
from qdrant_client import models as qmodels

from sentence_transformers import SentenceTransformer

from maintidoc import config
from maintidoc.access import parse_groups_field
from maintidoc.ocr import run_ocr

# ───────────────────────────────────────────────────────────────────────────
# Constantes
# ───────────────────────────────────────────────────────────────────────────
TEXT_DIM   = 384   # multilingual-e5-small
VISUAL_DIM = 512   # clip-ViT-B-32


# ───────────────────────────────────────────────────────────────────────────
# Helpers — découpage
# ───────────────────────────────────────────────────────────────────────────

def _chunk_text(text: str, chunk_size: int = config.CHUNK_SIZE,
                overlap: int = config.CHUNK_OVERLAP) -> list[str]:
    """
    Découpe *text* en segments chevauchants.

    Priorité aux coupures sur double-saut de ligne, puis sur espace.
    """
    if not text or not text.strip():
        return []

    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    current = ""

    for para in paragraphs:
        if len(current) + len(para) + 2 <= chunk_size:
            current = (current + "\n\n" + para).strip()
        else:
            if current:
                chunks.append(current)
            # Si le paragraphe seul dépasse chunk_size → découpe brute
            if len(para) > chunk_size:
                start = 0
                while start < len(para):
                    end = start + chunk_size
                    # cherche un espace pour ne pas couper un mot
                    if end < len(para):
                        sp = para.rfind(" ", start, end)
                        if sp > start:
                            end = sp
                    chunks.append(para[start:end].strip())
                    start = end - overlap
                current = ""
            else:
                current = para

    if current:
        chunks.append(current)

    # Dé-duplication d'éventuels chunks vides
    return [c for c in chunks if len(c) >= 20]


# ───────────────────────────────────────────────────────────────────────────
# Helpers — Qdrant
# ───────────────────────────────────────────────────────────────────────────

def _get_client() -> QdrantClient:
    """Renvoie un client Qdrant (local embarqué ou serveur Docker)."""
    if config.QDRANT_URL:
        return QdrantClient(url=config.QDRANT_URL)
    config.QDRANT_LOCAL_PATH.mkdir(parents=True, exist_ok=True)
    return QdrantClient(path=str(config.QDRANT_LOCAL_PATH))


def _ensure_collections(client: QdrantClient) -> None:
    """Crée (ou recrée) les deux collections Qdrant si elles n'existent pas."""
    existing = {c.name for c in client.get_collections().collections}

    if config.TEXT_COLLECTION not in existing:
        client.create_collection(
            collection_name=config.TEXT_COLLECTION,
            vectors_config=qmodels.VectorParams(
                size=TEXT_DIM,
                distance=qmodels.Distance.COSINE,
            ),
        )
        print(f"[Qdrant] Collection '{config.TEXT_COLLECTION}' créée ({TEXT_DIM} dim).")

    if config.VISUAL_COLLECTION not in existing:
        client.create_collection(
            collection_name=config.VISUAL_COLLECTION,
            vectors_config=qmodels.VectorParams(
                size=VISUAL_DIM,
                distance=qmodels.Distance.COSINE,
            ),
        )
        print(f"[Qdrant] Collection '{config.VISUAL_COLLECTION}' créée ({VISUAL_DIM} dim).")


# ───────────────────────────────────────────────────────────────────────────
# Helpers — extraction PDF
# ───────────────────────────────────────────────────────────────────────────

def _extract_page_text(page: pymupdf.Page) -> str:
    """Extrait le texte d'une page PyMuPDF."""
    return page.get_text("text") or ""


def _is_scanned_page(text: str) -> bool:
    """Renvoie True si la page semble être une image scannée (peu de texte)."""
    return len(text.strip()) < config.SCAN_CHAR_THRESHOLD


def _page_to_pil(page: pymupdf.Page, dpi: int = config.OCR_DPI) -> Image.Image:
    """Rend une page PDF en image PIL."""
    mat = pymupdf.Matrix(dpi / 72, dpi / 72)
    pix = page.get_pixmap(matrix=mat, colorspace=pymupdf.csRGB)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def _extract_embedded_images(doc: pymupdf.Document,
                              page: pymupdf.Page,
                              out_dir: Path,
                              doc_id: str,
                              page_num: int) -> list[dict]:
    """
    Extrait les images embarquées d'une page et les sauvegarde dans out_dir.

    Renvoie la liste de dicts {path, xref, page, image_index}.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: list[dict] = []
    for img_index, img_info in enumerate(page.get_images(full=True)):
        xref = img_info[0]
        try:
            img_data = doc.extract_image(xref)
            if not img_data:
                continue
            ext  = img_data.get("ext", "png")
            raw  = img_data.get("image", b"")
            if not raw:
                continue
            fname = f"{doc_id}_p{page_num:02d}_img{img_index:02d}.{ext}"
            fpath = out_dir / fname
            fpath.write_bytes(raw)
            saved.append({
                "path": str(fpath),
                "xref": xref,
                "page": page_num,
                "image_index": img_index,
            })
        except Exception as exc:
            print(f"    [WARN] Extraction image xref={xref} → {exc}")
    return saved


# ───────────────────────────────────────────────────────────────────────────
# Modèles d'embeddings (chargés une seule fois)
# ───────────────────────────────────────────────────────────────────────────

_text_model: SentenceTransformer | None = None
_clip_model: SentenceTransformer | None = None


def _get_text_model() -> SentenceTransformer:
    global _text_model
    if _text_model is None:
        print(f"[Modèle] Chargement {config.TEXT_EMBED_MODEL} …")
        _text_model = SentenceTransformer(config.TEXT_EMBED_MODEL)
    return _text_model


def _get_clip_model() -> SentenceTransformer:
    global _clip_model
    if _clip_model is None:
        print(f"[Modèle] Chargement {config.CLIP_IMAGE_MODEL} …")
        _clip_model = SentenceTransformer(config.CLIP_IMAGE_MODEL)
    return _clip_model


def _embed_texts(texts: list[str]) -> np.ndarray:
    """Encode une liste de passages texte (préfixe 'passage: ' pour e5)."""
    model = _get_text_model()
    is_e5 = "e5" in config.TEXT_EMBED_MODEL.lower()
    prefixed = [("passage: " + t if is_e5 else t) for t in texts]
    vecs = model.encode(prefixed, batch_size=32, show_progress_bar=False,
                        normalize_embeddings=True)
    return np.array(vecs, dtype=np.float32)


def _embed_images(images: list[Image.Image]) -> np.ndarray:
    """Encode une liste d'images PIL via CLIP."""
    model = _get_clip_model()
    vecs = model.encode(images, batch_size=8, show_progress_bar=False,
                        normalize_embeddings=True)
    return np.array(vecs, dtype=np.float32)


# ───────────────────────────────────────────────────────────────────────────
# Pipeline principal
# ───────────────────────────────────────────────────────────────────────────

def ingest_all(force_reingest: bool = False) -> dict:
    """
    Ingère l'intégralité du corpus dans Qdrant.

    Args:
        force_reingest: si True, supprime et recrée les collections.

    Returns:
        Dictionnaire de statistiques.
    """
    t_start = time.perf_counter()

    # ── Lecture inventaire ─────────────────────────────────────────────────
    df = pd.read_csv(config.INVENTAIRE_PATH, encoding="utf-8")
    print(f"[Inventaire] {len(df)} éléments chargés depuis {config.INVENTAIRE_PATH}")

    # ── Client Qdrant ──────────────────────────────────────────────────────
    client = _get_client()

    if force_reingest:
        for col in [config.TEXT_COLLECTION, config.VISUAL_COLLECTION]:
            try:
                client.delete_collection(col)
                print(f"[Qdrant] Collection '{col}' supprimée (force_reingest).")
            except Exception:
                pass

    _ensure_collections(client)

    # ── Compteurs ──────────────────────────────────────────────────────────
    stats = {
        "total_elements": len(df),
        "total_chunks": 0,
        "total_visual_points": 0,
        "scan_pages_ocr": 0,
        "errors": [],
    }

    text_points:   list[qmodels.PointStruct] = []
    visual_points: list[qmodels.PointStruct] = []

    # ── Itération sur chaque document ─────────────────────────────────────
    for idx, row in df.iterrows():
        doc_id   = str(row["document_id"])
        fichier  = str(row["fichier"])
        titre    = str(row["titre"])
        famille  = str(row["famille_equipement"])
        equip_id = str(row["equipement_id"])
        type_doc = str(row["type_document"])
        version  = str(row["version"])
        fmt      = str(row["format"])
        groupes  = parse_groups_field(str(row["groupe_acces"]))
        usage    = str(row.get("usage_test", "normal"))

        num_total = len(df)
        print(f"[{idx+1}/{num_total}] {doc_id} ({fmt})")

        img_out_dir = config.EXTRACTED_IMAGES_DIR / doc_id

        # ── CAS 1 : photographie JPG ───────────────────────────────────────
        if fmt == "image":
            img_path = config.CORPUS_DIR / fichier
            try:
                pil_img = Image.open(img_path).convert("RGB")
                vec = _embed_images([pil_img])[0]
                visual_points.append(qmodels.PointStruct(
                    id=str(uuid.uuid4()),
                    vector=vec.tolist(),
                    payload={
                        "document_id":        doc_id,
                        "titre":              titre,
                        "famille_equipement": famille,
                        "equipement_id":      equip_id,
                        "type_document":      type_doc,
                        "type_element":       "photo",
                        "groupe_acces":       groupes,
                        "page":               1,
                        "image_index":        0,
                        "image_path":         str(img_path),
                        "usage_test":         usage,
                        "version":            version,
                    }
                ))
                print(f"    → Photo indexée ({pil_img.width}×{pil_img.height})")
                stats["total_visual_points"] += 1
            except Exception as exc:
                msg = f"[ERROR] {doc_id}: {exc}"
                print(msg)
                stats["errors"].append(msg)
            continue

        # ── CAS 2 : document PDF ───────────────────────────────────────────
        pdf_path = config.CORPUS_DIR / fichier
        if not pdf_path.exists():
            msg = f"[MANQUANT] {pdf_path}"
            print(msg)
            stats["errors"].append(msg)
            continue

        try:
            doc = pymupdf.open(str(pdf_path))
        except Exception as exc:
            msg = f"[ERROR ouverture] {doc_id}: {exc}"
            print(msg)
            stats["errors"].append(msg)
            continue

        page_texts: dict[int, str] = {}  # page_num → texte consolidé

        for page_num in range(len(doc)):
            page = doc[page_num]

            # ── Extraction texte ─────────────────────────────────────────
            raw_text = _extract_page_text(page)

            if _is_scanned_page(raw_text):
                # Page scannée → OCR
                pil_page = _page_to_pil(page, dpi=config.OCR_DPI)
                ocr_res  = run_ocr(pil_page, engine=config.OCR_ENGINE)
                raw_text = ocr_res.text
                stats["scan_pages_ocr"] += 1
                print(f"    p.{page_num+1} [OCR {config.OCR_ENGINE}] "
                      f"{ocr_res.num_lines} lignes, conf={ocr_res.mean_confidence:.3f}")

                # Indexer la page scannée comme image
                pil_page_rgb = _page_to_pil(page, dpi=150)
                scan_path = img_out_dir / f"scan_p{page_num+1:02d}.png"
                img_out_dir.mkdir(parents=True, exist_ok=True)
                pil_page_rgb.save(str(scan_path))
                vec_img = _embed_images([pil_page_rgb])[0]
                visual_points.append(qmodels.PointStruct(
                    id=str(uuid.uuid4()),
                    vector=vec_img.tolist(),
                    payload={
                        "document_id":        doc_id,
                        "titre":              titre,
                        "famille_equipement": famille,
                        "equipement_id":      equip_id,
                        "type_document":      type_doc,
                        "type_element":       "scan",
                        "groupe_acces":       groupes,
                        "page":               page_num + 1,
                        "image_index":        0,
                        "image_path":         str(scan_path),
                        "usage_test":         usage,
                        "version":            version,
                        "ocr_text_preview":   raw_text[:300],
                    }
                ))
                stats["total_visual_points"] += 1
            else:
                # ── Images embarquées ────────────────────────────────────
                embedded = _extract_embedded_images(
                    doc, page, img_out_dir, doc_id, page_num + 1)

                for img_info in embedded:
                    try:
                        pil_img = Image.open(img_info["path"]).convert("RGB")
                        vec_img = _embed_images([pil_img])[0]
                        visual_points.append(qmodels.PointStruct(
                            id=str(uuid.uuid4()),
                            vector=vec_img.tolist(),
                            payload={
                                "document_id":        doc_id,
                                "titre":              titre,
                                "famille_equipement": famille,
                                "equipement_id":      equip_id,
                                "type_document":      type_doc,
                                "type_element":       "figure",
                                "groupe_acces":       groupes,
                                "page":               img_info["page"],
                                "image_index":        img_info["image_index"],
                                "image_path":         img_info["path"],
                                "usage_test":         usage,
                                "version":            version,
                            }
                        ))
                        stats["total_visual_points"] += 1
                    except Exception as exc:
                        print(f"    [WARN] embed image {img_info['path']}: {exc}")

            page_texts[page_num + 1] = raw_text

        doc.close()

        # ── Chunking + embedding texte ────────────────────────────────────
        all_chunks: list[tuple[int, int, str]] = []  # (page, chunk_idx, text)
        for page_num, page_text in page_texts.items():
            chunks = _chunk_text(page_text)
            for ci, chunk in enumerate(chunks):
                all_chunks.append((page_num, ci, chunk))

        if all_chunks:
            texts  = [c[2] for c in all_chunks]
            vecs   = _embed_texts(texts)
            for i, (page_num, ci, chunk) in enumerate(all_chunks):
                text_points.append(qmodels.PointStruct(
                    id=str(uuid.uuid4()),
                    vector=vecs[i].tolist(),
                    payload={
                        "document_id":        doc_id,
                        "titre":              titre,
                        "famille_equipement": famille,
                        "equipement_id":      equip_id,
                        "type_document":      type_doc,
                        "groupe_acces":       groupes,
                        "page":               page_num,
                        "chunk_index":        ci,
                        "texte_source":       chunk,
                        "usage_test":         usage,
                        "version":            version,
                    }
                ))
            stats["total_chunks"] += len(all_chunks)
            print(f"    → {len(all_chunks)} chunks texte créés")

    # ── Upsert en Qdrant (par lots de 100) ────────────────────────────────
    BATCH = 100

    print(f"\n[Qdrant] Upsert {len(text_points)} points texte …")
    for i in range(0, len(text_points), BATCH):
        client.upsert(
            collection_name=config.TEXT_COLLECTION,
            points=text_points[i:i + BATCH],
        )

    print(f"[Qdrant] Upsert {len(visual_points)} points visuels …")
    for i in range(0, len(visual_points), BATCH):
        client.upsert(
            collection_name=config.VISUAL_COLLECTION,
            points=visual_points[i:i + BATCH],
        )

    elapsed = time.perf_counter() - t_start
    stats["elapsed_sec"] = round(elapsed, 2)
    stats["total_visual_points"] = len(visual_points)
    stats["total_chunks"] = len(text_points)

    # ── Sauvegarde des stats ───────────────────────────────────────────────
    config.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    stats_path = config.RESULTS_DIR / "ingest_stats.json"
    stats_path.write_text(json.dumps(stats, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n✅ Ingestion terminée en {elapsed:.1f}s")
    print(f"   Chunks texte   : {len(text_points)}")
    print(f"   Points visuels : {len(visual_points)}")
    print(f"   Pages OCR      : {stats['scan_pages_ocr']}")
    print(f"   Erreurs        : {len(stats['errors'])}")
    return stats


# ───────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Pipeline d'ingestion MaintiDoc L2")
    parser.add_argument("--force", action="store_true",
                        help="Supprime et recrée les collections Qdrant")
    args = parser.parse_args()
    ingest_all(force_reingest=args.force)
