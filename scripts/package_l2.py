# -*- coding: utf-8 -*-
"""
Script de packaging — Livre 2 MaintiDoc.

Cree le fichier ZIP L2_MaintiDoc_ESSADEQ-HOUDIR-JABER.zip
conformement a l'arborescence attendue dans les consignes (section 3).

Usage :
    python scripts/package_l2.py
"""

from __future__ import annotations

import zipfile
from pathlib import Path
import datetime

ROOT = Path(__file__).resolve().parents[1]
OUT  = ROOT / "L2_MaintiDoc_ESSADEQ-HOUDIR-JABER.zip"

# Fichiers et dossiers a inclure dans le ZIP
INCLUDES = [
    # Code source
    "src/",
    # Tests
    "tests/",
    # Evaluation
    "eval/",
    # Scripts
    "scripts/",
    # Resultats (si presents)
    "results/",
    # Documentation
    "docs/veille_rag_L2.md",
    "docs/L1_MaintiDoc_ESSADEQ-HOUDIR-JABER_Rapport.pdf",
    "docs/L2_MaintiDoc_ESSADEQ-HOUDIR-JABER_Rapport.pdf",
    # Infrastructure
    "requirements.txt",
    "docker-compose.yml",
    ".gitattributes",
    ".gitignore",
    "README.md",
]

# Dossiers/fichiers a exclure (meme s'ils sont dans un dossier inclus)
EXCLUDES = {
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    "qdrant_db",          # Base de donnees locale (trop volumineux)
    "extracted_images",   # Images extraites (regenerables)
}


def should_exclude(path: Path) -> bool:
    """Renvoie True si le chemin doit etre exclu du ZIP."""
    for part in path.parts:
        if part in EXCLUDES:
            return True
        if part.endswith(".pyc"):
            return True
    return False


def package() -> None:
    """Cree le fichier ZIP du Livrable 2."""
    print(f"Packaging L2 -> {OUT.name}")
    count = 0

    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for item_str in INCLUDES:
            item = ROOT / item_str.rstrip("/")
            if not item.exists():
                print(f"  [MANQUANT] {item_str}")
                continue

            if item.is_file():
                rel = item.relative_to(ROOT)
                if not should_exclude(rel):
                    zf.write(item, str(rel))
                    count += 1
                    print(f"  + {rel}")
            elif item.is_dir():
                for f in sorted(item.rglob("*")):
                    if f.is_file():
                        rel = f.relative_to(ROOT)
                        if not should_exclude(rel):
                            zf.write(f, str(rel))
                            count += 1

    size_mb = OUT.stat().st_size / 1024 / 1024
    print(f"\nZIP cree : {OUT}")
    print(f"  Fichiers : {count}")
    print(f"  Taille   : {size_mb:.1f} Mo")


if __name__ == "__main__":
    package()
