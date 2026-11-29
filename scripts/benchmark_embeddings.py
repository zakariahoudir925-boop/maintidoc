# -*- coding: utf-8 -*-
"""
Benchmark des modeles d'embeddings texte — Livrable 2.

Compare :
  - intfloat/multilingual-e5-small  (384 dim, prefixe query:/passage:)
  - paraphrase-multilingual-MiniLM-L12-v2 (384 dim, sans prefixe)

Mesures : temps d'encodage, similarite cosinus sur paires pertinentes,
          usage memoire (RSS).

Usage :
    python scripts/benchmark_embeddings.py

Sortie :
    results/benchmark_embeddings.json
    results/benchmark_embeddings.md
"""

from __future__ import annotations

import sys
import os
import json
import time
import gc
from pathlib import Path

os.environ["MPLCONFIGDIR"] = str(Path(__file__).resolve().parents[1] / ".mpl_cache")

_ROOT = Path(__file__).resolve().parents[1]
_SRC  = _ROOT / "src"
for p in [str(_SRC), str(_ROOT)]:
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np
from sentence_transformers import SentenceTransformer

from maintidoc import config

# ─────────────────────────────────────────────────────────────────────────────
# Donnees de test
# ─────────────────────────────────────────────────────────────────────────────

QUERIES = [
    "Quelle est la procedure de remplacement de la garniture mecanique ?",
    "Comment identifier un defaut de roulement par analyse vibratoire ?",
    "Quelle est la periodicite de vidange de l'huile du compresseur AC-90 ?",
    "Que faire si le code alarme E05 s'affiche sur la pompe PX-250-H ?",
    "Quels sont les EPI obligatoires pour intervenir sur le circuit electrique ?",
]

PASSAGES = [
    "La garniture mecanique doit etre remplacee tous les 6000 heures de service ou des l'apparition d'une fuite visible. La procedure PP-PMP-001 decrit les etapes de demontage et de remontage.",
    "Le remplacement de la garniture mecanique necessite une consignation complete du groupe. Desserrer les vis du fouloir dans l'ordre diagonal. Nettoyer les portees avant la pose de la nouvelle garniture.",
    "Un defaut de roulement se manifeste par une elevation du niveau vibratoire, notamment aux frequences caracteristiques BPFO et BPFI. Un seuil d'alerte de 7,1 mm/s RMS est retenu pour ce type de machine.",
    "L'analyse vibratoire permet de detecter les defauts de roulement avant la defaillance. Les frequences BPFO et BPFI dependent du nombre de billes et du diametre primitif.",
    "La vidange de l'huile du compresseur AC-90 est prescrite tous les 8000 heures selon la fiche technique v2. Le seuil d'alarme de temperature est fixe a 100 degres Celsius.",
    "L'huile du compresseur doit etre analysee lors de chaque vidange. La duree de vie est de 8000 heures en conditions normales. Une contamination par l'eau necessite une vidange anticipee.",
    "Le code E05 indique un phenomene de cavitation ou de desamorcage. L'action corrective consiste a verifier le niveau du reservoir d'aspiration et a purger la pompe.",
    "En cas d'affichage du code E05, arreter la pompe, verifier l'alimentation en eau, controler la vanne d'aspiration. Si le probleme persiste, contacter le responsable maintenance.",
    "Les EPI obligatoires pour toute intervention sur le circuit electrique comprennent : gants isolants classe 2, ecran facial anti-arc, combinaison ignifugee, chaussures de securite.",
    "Avant toute intervention, s'assurer du consignation complete : coupure, condamnation, verification d'absence de tension. Attendre la decharge des condensateurs du variateur (5 minutes minimum).",
]

# Paires (query_index, passage_index) supposees pertinentes
RELEVANT_PAIRS = [
    (0, 0), (0, 1),  # garniture
    (1, 2), (1, 3),  # vibration
    (2, 4), (2, 5),  # huile compresseur
    (3, 6), (3, 7),  # E05
    (4, 8), (4, 9),  # EPI
]

IRRELEVANT_PAIRS = [
    (0, 4), (0, 8),  # garniture vs huile/EPI
    (1, 6), (2, 2),  # vibration vs E05, huile vs vibration
]


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    """Similarite cosinus entre deux vecteurs normalises."""
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))


def get_rss_mb() -> float:
    """Memoire RSS du processus courant en Mo."""
    try:
        import psutil
        import os
        process = psutil.Process(os.getpid())
        return process.memory_info().rss / 1024 / 1024
    except ImportError:
        return -1.0


def benchmark_model(
    model_name: str,
    use_prefix: bool = False,
) -> dict:
    """
    Charge le modele, encode les requetes et passages, calcule les metriques.

    Args:
        model_name: Nom HuggingFace du modele.
        use_prefix: Ajouter 'query:'/'passage:' pour les modeles E5.

    Returns:
        Dictionnaire de resultats.
    """
    print(f"\n[Modele] {model_name}")
    mem_before = get_rss_mb()

    # Chargement
    t_load = time.perf_counter()
    model  = SentenceTransformer(model_name)
    load_time = round(time.perf_counter() - t_load, 3)
    mem_after_load = get_rss_mb()
    print(f"  Chargement : {load_time:.2f}s  |  Memoire : {mem_after_load:.0f} Mo")

    # Encodage des requetes
    q_texts = [("query: " + q if use_prefix else q) for q in QUERIES]
    t0 = time.perf_counter()
    q_vecs = model.encode(q_texts, batch_size=16, normalize_embeddings=True)
    t_query = round(time.perf_counter() - t0, 4)

    # Encodage des passages
    p_texts = [("passage: " + p if use_prefix else p) for p in PASSAGES]
    t0 = time.perf_counter()
    p_vecs = model.encode(p_texts, batch_size=16, normalize_embeddings=True)
    t_passage = round(time.perf_counter() - t0, 4)

    mem_after_encode = get_rss_mb()

    # Similarites
    rel_sims   = [cosine_sim(q_vecs[qi], p_vecs[pi]) for qi, pi in RELEVANT_PAIRS]
    irrel_sims = [cosine_sim(q_vecs[qi], p_vecs[pi]) for qi, pi in IRRELEVANT_PAIRS]

    avg_rel   = round(float(np.mean(rel_sims)), 4)
    avg_irrel = round(float(np.mean(irrel_sims)), 4)
    gap       = round(avg_rel - avg_irrel, 4)

    dim = int(q_vecs.shape[1])

    print(f"  Dimension : {dim}")
    print(f"  Encode requetes ({len(QUERIES)}) : {t_query:.4f}s")
    print(f"  Encode passages ({len(PASSAGES)}) : {t_passage:.4f}s")
    print(f"  Similarite moy. pertinente : {avg_rel:.4f}")
    print(f"  Similarite moy. non-pertinente : {avg_irrel:.4f}")
    print(f"  Gap (pertinent - non-pertinent) : {gap:.4f}")

    # Liberation memoire
    del model
    gc.collect()

    return {
        "model":           model_name,
        "use_prefix":      use_prefix,
        "dimension":       dim,
        "load_time_s":     load_time,
        "query_encode_s":  t_query,
        "passage_encode_s": t_passage,
        "mem_load_mb":     round(mem_after_load - mem_before, 1),
        "mem_encode_mb":   round(mem_after_encode - mem_before, 1),
        "avg_sim_relevant": avg_rel,
        "avg_sim_irrelevant": avg_irrel,
        "gap_relevant_irrelevant": gap,
        "relevant_sims":   [round(s, 4) for s in rel_sims],
        "irrelevant_sims": [round(s, 4) for s in irrel_sims],
    }


def write_markdown(results: list[dict], out_path: Path) -> None:
    """Genere le rapport Markdown du benchmark embeddings."""
    lines = [
        "# Benchmark des modeles d'embeddings texte",
        "",
        "## Configuration",
        "",
        f"- Requetes : {len(QUERIES)}",
        f"- Passages : {len(PASSAGES)}",
        f"- Paires pertinentes testees : {len(RELEVANT_PAIRS)}",
        f"- Paires non-pertinentes testees : {len(IRRELEVANT_PAIRS)}",
        "",
        "## Resultats",
        "",
        "| Modele | Dim | Chargement (s) | Encode 5q (s) | Encode 10p (s) | Sim. pertinente | Sim. non-pert. | Gap |",
        "|---|---|---|---|---|---|---|---|",
    ]

    for r in results:
        name = r["model"].split("/")[-1]
        lines.append(
            f"| {name} | {r['dimension']} | {r['load_time_s']:.2f} | "
            f"{r['query_encode_s']:.4f} | {r['passage_encode_s']:.4f} | "
            f"{r['avg_sim_relevant']:.4f} | {r['avg_sim_irrelevant']:.4f} | "
            f"{r['gap_relevant_irrelevant']:.4f} |"
        )

    if results:
        best = max(results, key=lambda x: x["gap_relevant_irrelevant"])
        lines += [
            "",
            "## Recommandation",
            "",
            f"**Modele retenu : `{best['model']}`**",
            "",
            f"Ce modele presente le meilleur gap entre paires pertinentes et "
            f"non-pertinentes ({best['gap_relevant_irrelevant']:.4f}), "
            f"ce qui traduit une meilleure discrimination semantique sur le corpus "
            f"technique MaintiDoc en francais.",
            "",
            "Le prefixe `query:`/`passage:` est utilise pour les modeles de la famille "
            "E5 (obligatoire selon la documentation officielle du modele).",
        ]

    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n[Rapport] {out_path}")


def main() -> None:
    print("=" * 60)
    print("BENCHMARK EMBEDDINGS — MaintiDoc L2")
    print("=" * 60)

    models_to_test = [
        (config.TEXT_EMBED_MODEL,     True),   # multilingual-e5-small avec prefixe
        (config.TEXT_EMBED_ALT_MODEL, False),  # paraphrase-MiniLM sans prefixe
    ]

    all_results = []
    for model_name, use_prefix in models_to_test:
        try:
            res = benchmark_model(model_name, use_prefix=use_prefix)
            all_results.append(res)
        except Exception as exc:
            print(f"[ERREUR] {model_name} : {exc}")

    config.RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # JSON
    json_out = config.RESULTS_DIR / "benchmark_embeddings.json"
    json_out.write_text(json.dumps(all_results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[JSON] {json_out}")

    # Markdown
    md_out = config.RESULTS_DIR / "benchmark_embeddings.md"
    write_markdown(all_results, md_out)

    print("\n[OK] Benchmark embeddings termine.")


if __name__ == "__main__":
    main()
