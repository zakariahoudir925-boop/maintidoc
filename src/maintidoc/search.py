# -*- coding: utf-8 -*-
"""
Module de recherche multimodale MaintiDoc — Livrable 2.

Fournit trois moteurs :
  - TextSearchEngine    : recherche sémantique sur maintidoc_text
  - VisualSearchEngine  : recherche image (par texte ou par image) sur maintidoc_visual
  - MultimodalSearchEngine : fusion RRF des deux moteurs

Contrôle d'accès (CP1 + CP2) appliqué AVANT tout scoring vectoriel.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import numpy as np
from PIL import Image

# ── Import locaux ────────────────────────────────────────────────────────────
_SRC = Path(__file__).resolve().parents[2]
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from qdrant_client import QdrantClient
from qdrant_client import models as qmodels
from sentence_transformers import SentenceTransformer

from maintidoc import config
from maintidoc.access import (
    AccessDeniedError,
    UserIdentity,
    build_qdrant_access_filter,
    resolve_user,
)


# ═══════════════════════════════════════════════════════════════════════════════
# Dataclass résultat
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class SearchResult:
    """Résultat unifié renvoyé par tous les moteurs de recherche."""
    document_id:        str
    titre:              str
    page:               int
    score:              float
    snippet:            str            # Extrait texte ou "[IMAGE]"
    source:             str            # "text" | "visual_text" | "visual_image"
    metadata:           dict = field(default_factory=dict)

    def __repr__(self) -> str:
        return (f"SearchResult(id={self.document_id!r}, page={self.page}, "
                f"score={self.score:.4f}, source={self.source!r})")


# ═══════════════════════════════════════════════════════════════════════════════
# Fusion RRF
# ═══════════════════════════════════════════════════════════════════════════════

def rrf_fuse(
    results_lists: list[list[SearchResult]],
    k: int = config.RRF_K,
) -> list[SearchResult]:
    """
    Reciprocal Rank Fusion (RRF) sur plusieurs listes de résultats.

    Score RRF d'un document d = Σ 1 / (k + rang_i(d))
    La clé de déduplication est (document_id, page, source).
    """
    scores: dict[tuple, float] = {}
    best:   dict[tuple, SearchResult] = {}

    for result_list in results_lists:
        for rank, res in enumerate(result_list, start=1):
            key = (res.document_id, res.page, res.source)
            rrf_score = 1.0 / (k + rank)
            scores[key] = scores.get(key, 0.0) + rrf_score
            if key not in best:
                best[key] = res

    # Construction de la liste finale triée par score RRF décroissant
    fused: list[SearchResult] = []
    for key, total_score in sorted(scores.items(), key=lambda x: x[1], reverse=True):
        res = best[key]
        fused.append(SearchResult(
            document_id=res.document_id,
            titre=res.titre,
            page=res.page,
            score=round(total_score, 6),
            snippet=res.snippet,
            source=res.source,
            metadata=res.metadata,
        ))
    return fused


# ═══════════════════════════════════════════════════════════════════════════════
# Helpers partagés
# ═══════════════════════════════════════════════════════════════════════════════

def _get_client() -> QdrantClient:
    """Renvoie un client Qdrant (local embarqué ou serveur Docker)."""
    if config.QDRANT_URL:
        return QdrantClient(url=config.QDRANT_URL)
    config.QDRANT_LOCAL_PATH.mkdir(parents=True, exist_ok=True)
    return QdrantClient(path=str(config.QDRANT_LOCAL_PATH))


def _hits_to_results(hits: list, source: str) -> list[SearchResult]:
    """Convertit les ScoredPoint Qdrant en SearchResult."""
    results = []
    for hit in hits:
        p = hit.payload or {}
        snippet = p.get("texte_source", "")
        if not snippet:
            snippet = "[IMAGE]"
        elif len(snippet) > 300:
            snippet = snippet[:297] + "…"
        results.append(SearchResult(
            document_id=p.get("document_id", ""),
            titre=p.get("titre", ""),
            page=p.get("page", 0),
            score=round(hit.score, 6),
            snippet=snippet,
            source=source,
            metadata={
                "famille_equipement": p.get("famille_equipement", ""),
                "equipement_id":      p.get("equipement_id", ""),
                "type_document":      p.get("type_document", ""),
                "version":            p.get("version", ""),
                "usage_test":         p.get("usage_test", ""),
                "image_path":         p.get("image_path", ""),
                "chunk_index":        p.get("chunk_index", 0),
            },
        ))
    return results


# ═══════════════════════════════════════════════════════════════════════════════
# Moteur texte
# ═══════════════════════════════════════════════════════════════════════════════

class TextSearchEngine:
    """Recherche sémantique sur la collection maintidoc_text."""

    def __init__(self) -> None:
        print(f"[TextSearch] Chargement {config.TEXT_EMBED_MODEL} ...")
        self._model  = SentenceTransformer(config.TEXT_EMBED_MODEL)
        self._client = _get_client()
        self._is_e5  = "e5" in config.TEXT_EMBED_MODEL.lower()

    def _encode_query(self, query: str) -> list[float]:
        text = ("query: " + query) if self._is_e5 else query
        vec  = self._model.encode(text, normalize_embeddings=True)
        return vec.tolist()

    def search(
        self,
        query: str,
        user_id: str,
        top_k: int = 10,
    ) -> list[SearchResult]:
        """
        Recherche textuelle avec contrôle d'accès.

        Args:
            query:   Question en langage naturel.
            user_id: Identifiant de l'utilisateur (CP1).
            top_k:   Nombre maximum de résultats.

        Returns:
            Liste de SearchResult triée par score décroissant.

        Raises:
            AccessDeniedError: si l'utilisateur est inconnu.
        """
        user   = resolve_user(user_id)
        filtre = build_qdrant_access_filter(user)
        vec    = self._encode_query(query)

        hits = self._client.search(
            collection_name=config.TEXT_COLLECTION,
            query_vector=vec,
            query_filter=filtre,
            limit=top_k,
            with_payload=True,
        )
        return _hits_to_results(hits, source="text")


# ═══════════════════════════════════════════════════════════════════════════════
# Moteur visuel
# ═══════════════════════════════════════════════════════════════════════════════

class VisualSearchEngine:
    """
    Recherche image par requête texte (CLIP texte-image)
    ou par requête image (CLIP image-image).
    """

    def __init__(self) -> None:
        print(f"[VisualSearch] Chargement modele texte CLIP : {config.CLIP_TEXT_MODEL} ...")
        self._text_model = SentenceTransformer(config.CLIP_TEXT_MODEL)

        print(f"[VisualSearch] Chargement modele image CLIP : {config.CLIP_IMAGE_MODEL} ...")
        self._img_model  = SentenceTransformer(config.CLIP_IMAGE_MODEL)

        self._client = _get_client()

    def search_by_text(
        self,
        query: str,
        user_id: str,
        top_k: int = 10,
    ) -> list[SearchResult]:
        """Recherche d'images pertinentes a partir d'une requete texte."""
        user   = resolve_user(user_id)
        filtre = build_qdrant_access_filter(user)
        vec    = self._text_model.encode(query, normalize_embeddings=True).tolist()

        hits = self._client.search(
            collection_name=config.VISUAL_COLLECTION,
            query_vector=vec,
            query_filter=filtre,
            limit=top_k,
            with_payload=True,
        )
        return _hits_to_results(hits, source="visual_text")

    def search_by_image(
        self,
        image: Image.Image,
        user_id: str,
        top_k: int = 10,
    ) -> list[SearchResult]:
        """Recherche d'images similaires a partir d'une photographie."""
        user   = resolve_user(user_id)
        filtre = build_qdrant_access_filter(user)
        vec    = self._img_model.encode(image, normalize_embeddings=True).tolist()

        hits = self._client.search(
            collection_name=config.VISUAL_COLLECTION,
            query_vector=vec,
            query_filter=filtre,
            limit=top_k,
            with_payload=True,
        )
        return _hits_to_results(hits, source="visual_image")


# ═══════════════════════════════════════════════════════════════════════════════
# Moteur multimodal (fusion RRF)
# ═══════════════════════════════════════════════════════════════════════════════

class MultimodalSearchEngine:
    """
    Moteur combine : fusionne les resultats texte et visuels par RRF.

    Usage::

        engine = MultimodalSearchEngine()
        results = engine.search(
            "Quelle est la procedure de remplacement de la garniture ?",
            user_id="tech_pompe_n1"
        )
    """

    def __init__(self) -> None:
        self.text_engine   = TextSearchEngine()
        self.visual_engine = VisualSearchEngine()

    def search(
        self,
        query: str,
        user_id: str,
        top_k: int = 10,
        image: Optional[Image.Image] = None,
    ) -> list[SearchResult]:
        """
        Recherche multimodale avec fusion RRF.

        Args:
            query:   Question texte en langage naturel.
            user_id: Identifiant utilisateur.
            top_k:   Nombre de resultats finaux.
            image:   Photo optionnelle (search_by_image active si fournie).

        Returns:
            Liste de SearchResult fusionnee et triee par score RRF.
        """
        candidates: list[list[SearchResult]] = []

        txt_res = self.text_engine.search(query, user_id, top_k=top_k)
        if txt_res:
            candidates.append(txt_res)

        vis_txt_res = self.visual_engine.search_by_text(query, user_id, top_k=top_k)
        if vis_txt_res:
            candidates.append(vis_txt_res)

        if image is not None:
            vis_img_res = self.visual_engine.search_by_image(image, user_id, top_k=top_k)
            if vis_img_res:
                candidates.append(vis_img_res)

        if not candidates:
            return []

        fused = rrf_fuse(candidates, k=config.RRF_K)
        return fused[:top_k]


# ═══════════════════════════════════════════════════════════════════════════════
# Demo CLI
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Recherche MaintiDoc (CLI)")
    parser.add_argument("query", help="Question a poser")
    parser.add_argument("--user", default="tech_pompe_n1", help="ID utilisateur")
    parser.add_argument("--mode", choices=["text", "multimodal"], default="multimodal")
    parser.add_argument("--top", type=int, default=5)
    args = parser.parse_args()

    print(f"\nRequete : {args.query!r}")
    print(f"   Utilisateur : {args.user}  |  Mode : {args.mode}\n")

    if args.mode == "text":
        engine = TextSearchEngine()
        results = engine.search(args.query, args.user, top_k=args.top)
    else:
        engine = MultimodalSearchEngine()
        results = engine.search(args.query, args.user, top_k=args.top)

    for i, r in enumerate(results, 1):
        print(f"[{i}] {r.document_id}  p.{r.page}  score={r.score:.4f}  ({r.source})")
        print(f"     {r.snippet[:120]}")
        print()
