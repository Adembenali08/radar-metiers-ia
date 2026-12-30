"""Tests simples du nettoyage et du classement par niveau."""

import pandas as pd

from juniors import trouver_niveau
from nettoyage import normaliser, retirer_doublons


def creer_offre(id, ville="Paris", salaire=None):
    """Crée une fausse offre pour les tests."""
    return {
        "id": id,
        "titre": "Data Scientist (H/F)",
        "entreprise": "Entreprise Test",
        "ville": ville,
        "salaire_min": salaire,
        "date_publication": "2026-12-01",
    }


def test_normaliser():
    assert normaliser("DATA  Scientist (H/F)") == "data scientist h f"


def test_doublon_garde_l_offre_avec_salaire():
    offres = pd.DataFrame([creer_offre("1"), creer_offre("2", salaire=45000)])
    assert retirer_doublons(offres)["id"].tolist() == ["2"]


def test_deux_villes_ne_sont_pas_un_doublon():
    offres = pd.DataFrame([creer_offre("1"), creer_offre("2", ville="Lyon")])
    assert len(retirer_doublons(offres)) == 2


def test_niveaux():
    assert trouver_niveau("Data Scientist Junior") == "junior"
    assert trouver_niveau("Lead Data Engineer (H/F)") == "sénior"
    assert trouver_niveau("Data Engineer F/H") == "non précisé"


def test_stage_passe_avant_junior():
    assert trouver_niveau("Stage - Analyste Junior") == "stage ou alternance"