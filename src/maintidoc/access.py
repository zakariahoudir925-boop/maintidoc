# -*- coding: utf-8 -*-
"""Modèle d'accès et filtrage Qdrant avant récupération (Point de contrôle CP1 / CP2)."""
from dataclasses import dataclass
from typing import Dict, List
from qdrant_client import models


class AccessDeniedError(PermissionError):
    """Levée lorsqu'un utilisateur inconnu ou sans groupe tente d'interroger l'index."""


@dataclass(frozen=True)
class UserIdentity:
    user_id: str
    display_name: str
    role: str
    groups: List[str]


# Utilisateurs fictifs de démonstration (aucune donnée personnelle réelle)
DEMO_USERS: Dict[str, UserIdentity] = {
    "tech_pompe_n1": UserIdentity(
        user_id="tech_pompe_n1",
        display_name="Technicien N1 Pompes (fictif)",
        role="technicien_n1",
        groups=["techniciens_pompes"],
    ),
    "tech_pompe_senior": UserIdentity(
        user_id="tech_pompe_senior",
        display_name="Technicien Senior Pompes (fictif)",
        role="technicien_senior",
        groups=["techniciens_pompes"],
    ),
    "tech_comp_n1": UserIdentity(
        user_id="tech_comp_n1",
        display_name="Technicien N1 Compresseurs (fictif)",
        role="technicien_n1",
        groups=["techniciens_compresseurs"],
    ),
    "resp_maintenance": UserIdentity(
        user_id="resp_maintenance",
        display_name="Responsable Maintenance (fictif)",
        role="responsable",
        groups=["techniciens_pompes", "techniciens_compresseurs", "responsables"],
    ),
    "admin_corpus": UserIdentity(
        user_id="admin_corpus",
        display_name="Administrateur Corpus (fictif)",
        role="administrateur",
        groups=["techniciens_pompes", "techniciens_compresseurs", "responsables", "administrateur"],
    ),
}


def resolve_user(user_id: str) -> UserIdentity:
    """CP1 : Résout l'identité et vérifie la présence d'au moins un groupe."""
    user = DEMO_USERS.get(user_id)
    if user is None or not user.groups:
        raise AccessDeniedError(f"Utilisateur non authentifié ou sans groupe d'accès : {user_id!r}")
    return user


def parse_groups_field(raw: str) -> List[str]:
    """Parse le champ groupe_acces de inventaire.csv (séparateur ';')."""
    return [g.strip() for g in (raw or "").split(";") if g.strip()]


def build_qdrant_access_filter(user: UserIdentity) -> models.Filter:
    """CP2 : Construit le filtre payload Qdrant exécuté AVANT le scoring vectoriel."""
    return models.Filter(
        must=[
            models.FieldCondition(
                key="groupe_acces",
                match=models.MatchAny(any=list(user.groups)),
            )
        ]
    )
