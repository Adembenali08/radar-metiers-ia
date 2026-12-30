"""Classe par niveau les offres qui contiennent le mot « junior »."""

import json
from pathlib import Path

import pandas as pd

from nettoyage import normaliser, retirer_doublons

DOSSIER_BRUT = Path(__file__).resolve().parent.parent / "data" / "raw"

MOTS_STAGE = {"stage", "stagiaire", "intern", "internship", "alternance", "alternant"}
MOTS_JUNIOR = {"junior", "débutant", "débutante", "diplômé", "diplômée"}
MOTS_SENIOR = {"senior", "sénior", "confirmé", "confirmée", "expérimenté", "expérimentée",
               "lead", "staff", "principal", "expert", "manager"}


def trouver_niveau(titre):
    """"Lead Data Engineer (H/F)" -> "senior" """
    mots = set(normaliser(titre).split())
    if mots & MOTS_STAGE:
        return "stage ou alternance"
    if mots & MOTS_JUNIOR:
        return "junior"
    if mots & MOTS_SENIOR:
        return "sénior"
    return "non précisé"


def lire_offres():
    """Lit les 4 fichiers juniors et renvoie un tableau d'offres."""
    lignes = []
    for fichier in sorted(DOSSIER_BRUT.glob("*__junior.json")):
        for offre in json.loads(fichier.read_text(encoding="utf-8"))["results"]:
            lignes.append(
                {
                    "id": offre["id"],
                    "titre": offre["title"],
                    "entreprise": offre["company"].get("display_name"),
                    "ville": offre["location"]["display_name"],
                    "salaire_min": offre.get("salary_min"),
                    "date_publication": offre["created"],
                }
            )
    return pd.DataFrame(lignes).drop_duplicates(subset="id")


def compter_niveaux():
    """Renvoie un tableau : niveau, nombre d'offres."""
    offres = retirer_doublons(lire_offres())
    offres["niveau"] = offres["titre"].apply(trouver_niveau)
    return offres["niveau"].value_counts().reset_index(name="nombre")


if __name__ == "__main__":
    print(compter_niveaux())

if __name__ == "__main__":
    print(compter_niveaux())