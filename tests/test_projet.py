"""Tests simples du nettoyage, du classement par niveau et du modèle."""

import pandas as pd

from juniors import trouver_niveau
from modele import creer_modele, deviner, masquer_metiers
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


def test_masquer_metiers():
    texte = masquer_metiers("Data Scientist ou Ingénieur Python").split()
    assert texte == ["ou", "Python"]


def test_le_modele_reconnait_un_texte_simple():
    textes = ["pipelines spark airflow"] * 3 + ["statistiques et prévisions"] * 3
    metiers = ["data engineer"] * 3 + ["data scientist"] * 3
    modele = creer_modele().fit(textes, metiers)
    assert deviner(modele, "je connais spark et airflow").index[0] == "data engineer"
