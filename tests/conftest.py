# -*- coding: utf-8 -*-
"""Fixtures communes pour la suite de tests MaintiDoc."""
import sys
import csv
from pathlib import Path
from typing import Dict, List

import pytest

# Ajout du src/ au path pour que pytest trouve maintidoc
_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from maintidoc import config
from maintidoc.access import (
    DEMO_USERS,
    UserIdentity,
    resolve_user,
    parse_groups_field,
    build_qdrant_access_filter,
)


# ─────────────────────────────────────────────────────────────────────────────
# Fixtures : identites utilisateur
# ─────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def tech_pompe() -> UserIdentity:
    """Technicien N1 pompes (groupes = ['techniciens_pompes'])."""
    return resolve_user("tech_pompe_n1")


@pytest.fixture
def tech_comp() -> UserIdentity:
    """Technicien N1 compresseurs (groupes = ['techniciens_compresseurs'])."""
    return resolve_user("tech_comp_n1")


@pytest.fixture
def resp_maint() -> UserIdentity:
    """Responsable maintenance (groupes pompes + compresseurs + responsables)."""
    return resolve_user("resp_maintenance")


@pytest.fixture
def admin() -> UserIdentity:
    """Administrateur corpus (tous les groupes)."""
    return resolve_user("admin_corpus")


# ─────────────────────────────────────────────────────────────────────────────
# Fixture : inventaire charge
# ─────────────────────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def inventaire_rows() -> List[Dict[str, str]]:
    """Charge inventaire.csv une seule fois pour toute la session de tests."""
    path = config.INVENTAIRE_PATH
    if not path.exists():
        pytest.skip(f"inventaire.csv introuvable : {path}")
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


@pytest.fixture(scope="session")
def groups_by_doc(inventaire_rows) -> Dict[str, List[str]]:
    """Mapping document_id -> liste de groupes d'acces."""
    return {
        row["document_id"]: parse_groups_field(row["groupe_acces"])
        for row in inventaire_rows
    }
