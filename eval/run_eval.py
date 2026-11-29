# -*- coding: utf-8 -*-
"""
Script d'evaluation MaintiDoc — Livrable 2.

Calcule les metriques de recuperation sur 20 questions de reference :
  - Recall@5  : proportion des documents attendus retrouves dans le top-5
  - Recall@10 : idem dans le top-10
  - MRR@10    : Mean Reciprocal Rank dans le top-10
  - nDCG@5    : Normalized Discounted Cumulative Gain dans le top-5

Compare recherche texte seul vs multimodale (texte + vision).

Usage :
    python eval/run_eval.py
    python eval/run_eval.py --mode text
    python eval/run_eval.py --top 5
"""

from __future__ import annotations

import sys
import json
import math
import time
import argparse
from pathlib import Path

# ── Ajout du chemin src/ ─────────────────────────────────────────────────────
_ROOT = Path(__file__).resolve().parents[1]
_SRC  = _ROOT / "src"
for p in [str(_SRC), str(_ROOT)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from maintidoc import config

QUESTIONS_PATH = Path(__file__).parent / "questions_eval.json"
RESULTS_DIR    = config.RESULTS_DIR


# ═══════════════════════════════════════════════════════════════════════════════
# Metriques
# ═══════════════════════════════════════════════════════════════════════════════

def recall_at_k(retrieved_ids: list[str], expected_ids: list[str], k: int) -> float:
    """Recall@k = |retrieved[:k] ∩ expected| / |expected|"""
    if not expected_ids:
        return 0.0
    top_k = set(retrieved_ids[:k])
    hits  = sum(1 for eid in expected_ids if eid in top_k)
    return hits / len(expected_ids)


def mrr_at_k(retrieved_ids: list[str], expected_ids: list[str], k: int) -> float:
    """MRR@k = 1 / rang_premier_document_pertinent (ou 0)"""
    expected_set = set(expected_ids)
    for rank, rid in enumerate(retrieved_ids[:k], start=1):
        if rid in expected_set:
            return 1.0 / rank
    return 0.0


def ndcg_at_k(retrieved_ids: list[str], expected_ids: list[str], k: int) -> float:
    """nDCG@k avec pertinence binaire (1 si attendu, 0 sinon)."""
    expected_set = set(expected_ids)

    def dcg(ranked: list[str]) -> float:
        return sum(
            1.0 / math.log2(i + 2)
            for i, rid in enumerate(ranked[:k])
            if rid in expected_set
        )

    actual_dcg  = dcg(retrieved_ids)
    # IDCG : tous les documents attendus en tete
    ideal_top   = list(expected_ids)[:k]
    ideal_dcg   = dcg(ideal_top)
    return actual_dcg / ideal_dcg if ideal_dcg > 0 else 0.0


# ═══════════════════════════════════════════════════════════════════════════════
# Evaluation d'une question
# ═══════════════════════════════════════════════════════════════════════════════

def evaluate_question(
    question: dict,
    text_engine,
    multi_engine,
    user_id: str,
    top_k: int = 10,
) -> dict:
    """
    Evalue une question sur les deux moteurs.

    Returns:
        dict avec les metriques par moteur et les resultats bruts.
    """
    q_id     = question["id"]
    query    = question["question"]
    expected = question["expected_documents"]
    famille  = question.get("famille", "")

    # Choix de l'utilisateur selon la famille
    if famille == "pompes":
        uid = "tech_pompe_senior"
    elif famille == "compresseurs":
        uid = "tech_comp_n1"
    else:
        uid = "resp_maintenance"   # cross-famille ou securite

    # Resultats texte seul
    t0 = time.perf_counter()
    try:
        txt_results  = text_engine.search(query, uid, top_k=top_k)
        txt_ids      = [r.document_id for r in txt_results]
        txt_latency  = round(time.perf_counter() - t0, 3)
    except Exception as exc:
        txt_ids, txt_latency = [], 0.0
        print(f"  [WARN] Texte {q_id}: {exc}")

    # Resultats multimodaux
    t0 = time.perf_counter()
    try:
        multi_results = multi_engine.search(query, uid, top_k=top_k)
        multi_ids     = [r.document_id for r in multi_results]
        multi_latency = round(time.perf_counter() - t0, 3)
    except Exception as exc:
        multi_ids, multi_latency = [], 0.0
        print(f"  [WARN] Multi {q_id}: {exc}")

    return {
        "id":       q_id,
        "question": query,
        "type":     question.get("type", ""),
        "famille":  famille,
        "difficulte": question.get("difficulte", ""),
        "expected": expected,
        "text": {
            "retrieved":  txt_ids[:top_k],
            "recall_5":   round(recall_at_k(txt_ids, expected, 5), 4),
            "recall_10":  round(recall_at_k(txt_ids, expected, 10), 4),
            "mrr_10":     round(mrr_at_k(txt_ids, expected, 10), 4),
            "ndcg_5":     round(ndcg_at_k(txt_ids, expected, 5), 4),
            "latency_s":  txt_latency,
        },
        "multimodal": {
            "retrieved":  multi_ids[:top_k],
            "recall_5":   round(recall_at_k(multi_ids, expected, 5), 4),
            "recall_10":  round(recall_at_k(multi_ids, expected, 10), 4),
            "mrr_10":     round(mrr_at_k(multi_ids, expected, 10), 4),
            "ndcg_5":     round(ndcg_at_k(multi_ids, expected, 5), 4),
            "latency_s":  multi_latency,
        },
    }


# ═══════════════════════════════════════════════════════════════════════════════
# Rapport
# ═══════════════════════════════════════════════════════════════════════════════

def _avg(values: list[float]) -> float:
    return round(sum(values) / len(values), 4) if values else 0.0


def build_summary(results: list[dict]) -> dict:
    """Calcule les moyennes globales et par type de question."""
    txt_r5   = [r["text"]["recall_5"]  for r in results]
    txt_r10  = [r["text"]["recall_10"] for r in results]
    txt_mrr  = [r["text"]["mrr_10"]    for r in results]
    txt_ndcg = [r["text"]["ndcg_5"]    for r in results]
    mul_r5   = [r["multimodal"]["recall_5"]  for r in results]
    mul_r10  = [r["multimodal"]["recall_10"] for r in results]
    mul_mrr  = [r["multimodal"]["mrr_10"]    for r in results]
    mul_ndcg = [r["multimodal"]["ndcg_5"]    for r in results]

    types = sorted({r["type"] for r in results})
    by_type = {}
    for t in types:
        subset = [r for r in results if r["type"] == t]
        by_type[t] = {
            "n": len(subset),
            "text_recall_5":      _avg([r["text"]["recall_5"]       for r in subset]),
            "multimodal_recall_5": _avg([r["multimodal"]["recall_5"] for r in subset]),
            "text_mrr_10":        _avg([r["text"]["mrr_10"]          for r in subset]),
            "multimodal_mrr_10":  _avg([r["multimodal"]["mrr_10"]    for r in subset]),
        }

    return {
        "n_questions": len(results),
        "text_only": {
            "mean_recall_5":  _avg(txt_r5),
            "mean_recall_10": _avg(txt_r10),
            "mean_mrr_10":    _avg(txt_mrr),
            "mean_ndcg_5":    _avg(txt_ndcg),
        },
        "multimodal": {
            "mean_recall_5":  _avg(mul_r5),
            "mean_recall_10": _avg(mul_r10),
            "mean_mrr_10":    _avg(mul_mrr),
            "mean_ndcg_5":    _avg(mul_ndcg),
        },
        "by_type": by_type,
    }


def write_markdown_report(results: list[dict], summary: dict, out_path: Path) -> None:
    """Genere le rapport Markdown de l'evaluation."""
    lines = [
        "# Rapport d'evaluation MaintiDoc — Livrable 2",
        "",
        f"**Questions evaluees :** {summary['n_questions']}  ",
        "**Modele texte :** `intfloat/multilingual-e5-small`  ",
        "**Modele visuel :** `sentence-transformers/clip-ViT-B-32`  ",
        "",
        "---",
        "",
        "## 1. Resultats globaux",
        "",
        "| Metrique | Texte seul | Multimodal | Gain |",
        "|---|---|---|---|",
    ]

    s = summary
    for metric, label in [
        ("mean_recall_5",  "Recall@5"),
        ("mean_recall_10", "Recall@10"),
        ("mean_mrr_10",    "MRR@10"),
        ("mean_ndcg_5",    "nDCG@5"),
    ]:
        t_val = s["text_only"][metric]
        m_val = s["multimodal"][metric]
        gain  = round(m_val - t_val, 4)
        sign  = "+" if gain >= 0 else ""
        lines.append(f"| {label} | {t_val:.4f} | {m_val:.4f} | {sign}{gain:.4f} |")

    lines += [
        "",
        "## 2. Resultats par type de question",
        "",
        "| Type | N | Texte Recall@5 | Multimodal Recall@5 | Texte MRR@10 | Multi MRR@10 |",
        "|---|---|---|---|---|---|",
    ]

    for t, vals in s["by_type"].items():
        lines.append(
            f"| {t} | {vals['n']} | {vals['text_recall_5']:.4f} | "
            f"{vals['multimodal_recall_5']:.4f} | "
            f"{vals['text_mrr_10']:.4f} | {vals['multimodal_mrr_10']:.4f} |"
        )

    lines += [
        "",
        "## 3. Detail par question",
        "",
        "| ID | Type | Difficulte | Texte R@5 | Multi R@5 | Texte MRR@10 | Multi MRR@10 |",
        "|---|---|---|---|---|---|---|",
    ]

    for r in results:
        lines.append(
            f"| {r['id']} | {r['type']} | {r['difficulte']} | "
            f"{r['text']['recall_5']:.4f} | {r['multimodal']['recall_5']:.4f} | "
            f"{r['text']['mrr_10']:.4f} | {r['multimodal']['mrr_10']:.4f} |"
        )

    lines += [
        "",
        "---",
        "",
        "> **Note** : les metriques sont calculees par rapport aux documents de reference "
        "definis dans `eval/questions_eval.json`. La recherche multimodale fusionne "
        "les resultats texte et visuels par Reciprocal Rank Fusion (k=60).",
    ]

    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[Rapport] {out_path}")


# ═══════════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════════

def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluation MaintiDoc L2")
    parser.add_argument("--top",  type=int, default=10, help="Nombre de resultats (defaut 10)")
    parser.add_argument("--user", default="resp_maintenance", help="Utilisateur par defaut")
    args = parser.parse_args()

    # Chargement des questions
    questions = json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))
    print(f"[Eval] {len(questions)} questions chargees depuis {QUESTIONS_PATH}")

    # Import des moteurs (apres l'indexation)
    try:
        from maintidoc.search import TextSearchEngine, MultimodalSearchEngine
        text_engine  = TextSearchEngine()
        multi_engine = MultimodalSearchEngine()
    except Exception as exc:
        print(f"[ERREUR] Impossible de charger les moteurs : {exc}")
        print("[INFO] Verifiez que l'ingestion a ete executee (python -m maintidoc.ingest)")
        sys.exit(1)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    all_results = []
    for i, q in enumerate(questions, 1):
        print(f"[{i:02d}/{len(questions)}] {q['id']} — {q['question'][:60]}...")
        res = evaluate_question(q, text_engine, multi_engine, args.user, top_k=args.top)
        all_results.append(res)
        print(f"       Texte R@5={res['text']['recall_5']:.3f}  "
              f"Multi R@5={res['multimodal']['recall_5']:.3f}  "
              f"MRR@10 txt={res['text']['mrr_10']:.3f} multi={res['multimodal']['mrr_10']:.3f}")

    summary = build_summary(all_results)

    # Sauvegarde JSON
    json_out = RESULTS_DIR / "eval_results.json"
    json_out.write_text(
        json.dumps({"summary": summary, "results": all_results}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"\n[Eval] Resultats sauvegardes : {json_out}")

    # Rapport Markdown
    md_out = RESULTS_DIR / "eval_summary.md"
    write_markdown_report(all_results, summary, md_out)

    # Affichage console
    print("\n" + "=" * 60)
    print("RESUME EVALUATION")
    print("=" * 60)
    for label, key in [("Recall@5", "mean_recall_5"), ("Recall@10", "mean_recall_10"),
                        ("MRR@10",   "mean_mrr_10"),   ("nDCG@5",   "mean_ndcg_5")]:
        t = summary["text_only"][key]
        m = summary["multimodal"][key]
        print(f"  {label:12s} | Texte={t:.4f}  Multimodal={m:.4f}  Gain={m-t:+.4f}")
    print("=" * 60)


if __name__ == "__main__":
    main()
