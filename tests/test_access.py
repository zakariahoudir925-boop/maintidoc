# -*- coding: utf-8 -*-
"""
Tests du controle d'acces MaintiDoc (CP1 / CP2).

Verifications :
  - Utilisateurs connus / inconnus (CP1)
  - Filtres Qdrant par groupe (CP2)
  - Cloisonnement entre famille_1 (pompes) et famille_2 (compresseurs)
  - Documents HSE a acces restreint (responsables seulement)

Execution :
    pytest tests/test_access.py -v
"""

import sys
from pathlib import Path

import pytest

_SRC = Path(__file__).resolve().parents[2] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from maintidoc.access import (
    AccessDeniedError,
    UserIdentity,
    build_qdrant_access_filter,
    parse_groups_field,
    resolve_user,
    DEMO_USERS,
)


# ─────────────────────────────────────────────────────────────────────────────
# Fixtures
# ─────────────────────────────────────────────────────────────────────────────

@pytest.fixture
def tech_pompe():
    return resolve_user("tech_pompe_n1")


@pytest.fixture
def tech_comp():
    return resolve_user("tech_comp_n1")


@pytest.fixture
def resp():
    return resolve_user("resp_maintenance")


@pytest.fixture
def admin():
    return resolve_user("admin_corpus")


# ─────────────────────────────────────────────────────────────────────────────
# TC-01 : CP1 — resolve_user sur un utilisateur valide
# ─────────────────────────────────────────────────────────────────────────────

def test_resolve_known_user_pompe(tech_pompe):
    """TC-01a : tech_pompe_n1 est resolu correctement."""
    assert tech_pompe.user_id == "tech_pompe_n1"
    assert tech_pompe.role    == "technicien_n1"
    assert "techniciens_pompes" in tech_pompe.groups


def test_resolve_known_user_resp(resp):
    """TC-01b : resp_maintenance est resolu correctement."""
    assert resp.role == "responsable"
    assert "techniciens_pompes"       in resp.groups
    assert "techniciens_compresseurs" in resp.groups
    assert "responsables"             in resp.groups


# ─────────────────────────────────────────────────────────────────────────────
# TC-02 : CP1 — utilisateur inconnu leve AccessDeniedError
# ─────────────────────────────────────────────────────────────────────────────

def test_unknown_user_raises():
    """TC-02 : un identifiant inconnu doit lever AccessDeniedError."""
    with pytest.raises(AccessDeniedError):
        resolve_user("hacker_anonymous")


def test_empty_user_id_raises():
    """TC-02b : chaine vide -> AccessDeniedError."""
    with pytest.raises(AccessDeniedError):
        resolve_user("")


# ─────────────────────────────────────────────────────────────────────────────
# TC-03 : CP2 — filtre Qdrant : tech_pompe ne voit que son groupe
# ─────────────────────────────────────────────────────────────────────────────

def test_filter_pompe_only(tech_pompe):
    """TC-03 : le filtre de tech_pompe_n1 inclut UNIQUEMENT techniciens_pompes."""
    filtre = build_qdrant_access_filter(tech_pompe)
    must_conditions = filtre.must
    assert len(must_conditions) == 1
    cond = must_conditions[0]
    assert cond.key == "groupe_acces"
    allowed_groups = cond.match.any
    assert "techniciens_pompes" in allowed_groups
    assert "techniciens_compresseurs" not in allowed_groups


def test_filter_comp_only(tech_comp):
    """TC-04 : le filtre de tech_comp_n1 inclut UNIQUEMENT techniciens_compresseurs."""
    filtre = build_qdrant_access_filter(tech_comp)
    cond   = filtre.must[0]
    assert "techniciens_compresseurs" in cond.match.any
    assert "techniciens_pompes" not in cond.match.any


# ─────────────────────────────────────────────────────────────────────────────
# TC-05 : HSE — fiche_secu_consignation_pompe restreinte aux responsables
# ─────────────────────────────────────────────────────────────────────────────

def test_hse_doc_restricted_to_responsables():
    """
    TC-05 : fiche_secu_consignation_pompe a groupe_acces = 'responsables'.
    tech_pompe_n1 ne doit pas y avoir acces (son filtre n'inclut pas 'responsables').
    """
    doc_groupe_acces = ["responsables"]

    tech = resolve_user("tech_pompe_n1")
    filtre = build_qdrant_access_filter(tech)
    allowed = set(filtre.must[0].match.any)

    assert not set(doc_groupe_acces) & allowed, (
        "tech_pompe_n1 ne devrait pas voir ce document HSE "
        "(doc_groupes=" + str(doc_groupe_acces) + ", tech_groupes=" + str(allowed) + ")"
    )


def test_hse_doc_accessible_to_resp(resp):
    """TC-06 : resp_maintenance PEUT acceder aux documents HSE."""
    doc_groupe_acces = ["responsables"]
    filtre  = build_qdrant_access_filter(resp)
    allowed = set(filtre.must[0].match.any)
    assert set(doc_groupe_acces) & allowed


# ─────────────────────────────────────────────────────────────────────────────
# TC-07 : resp_maintenance voit les deux familles
# ─────────────────────────────────────────────────────────────────────────────

def test_resp_sees_both_families(resp):
    """TC-07 : le responsable a acces aux pompes ET aux compresseurs."""
    filtre  = build_qdrant_access_filter(resp)
    allowed = set(filtre.must[0].match.any)
    assert "techniciens_pompes"       in allowed
    assert "techniciens_compresseurs" in allowed
    assert "responsables"             in allowed


# ─────────────────────────────────────────────────────────────────────────────
# TC-08 : admin_corpus voit tout
# ─────────────────────────────────────────────────────────────────────────────

def test_admin_sees_everything(admin):
    """TC-08 : l'administrateur a acces a tous les groupes definis."""
    filtre  = build_qdrant_access_filter(admin)
    allowed = set(filtre.must[0].match.any)
    assert "techniciens_pompes"       in allowed
    assert "techniciens_compresseurs" in allowed
    assert "responsables"             in allowed
    assert "administrateur"           in allowed


# ─────────────────────────────────────────────────────────────────────────────
# TC-09 : parse_groups_field
# ─────────────────────────────────────────────────────────────────────────────

def test_parse_groups_field_multi():
    """TC-09a : separateur ';' correct."""
    result = parse_groups_field("techniciens_pompes ; responsables")
    assert result == ["techniciens_pompes", "responsables"]


def test_parse_groups_field_single():
    """TC-09b : un seul groupe."""
    assert parse_groups_field("responsables") == ["responsables"]


def test_parse_groups_field_empty():
    """TC-09c : chaine vide -> liste vide."""
    assert parse_groups_field("") == []


# ─────────────────────────────────────────────────────────────────────────────
# TC-10 : tech_comp ne voit pas les documents pompes
# ─────────────────────────────────────────────────────────────────────────────

def test_tech_comp_cannot_access_pompe_docs(tech_comp):
    """TC-10 : tech_comp_n1 ne doit pas acceder aux documents pompes."""
    filtre  = build_qdrant_access_filter(tech_comp)
    allowed = set(filtre.must[0].match.any)
    assert "techniciens_pompes" not in allowed
