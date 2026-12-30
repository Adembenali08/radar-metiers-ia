"""Retire les annonces publiées plusieurs fois et range le résultat dans offres_propres."""

import re
import sqlite3
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent / "data" / "radar.db"


def normaliser(texte):
    """"DATA  Scientist (H/F)" -> "data scientist h f" """
    texte = texte.lower()
    texte = re.sub(r"\W+", " ", texte)  # tout ce qui n'est pas lettre ou chiffre
    return texte.strip()


def creer_cle(offre):
    """Deux offres avec la même clé sont considérées comme la même annonce."""
    # Sans entreprise, on ne peut pas comparer : l'offre garde une clé unique
    if pd.isna(offre["entreprise"]):
        return offre["id"]
    morceaux = [offre["titre"], offre["entreprise"], offre["ville"]]
    return " | ".join(normaliser(morceau) for morceau in morceaux)


def retirer_doublons(offres):
    """Garde une seule offre par clé : avec salaire si possible, puis la plus récente."""
    offres = offres.copy()
    offres["cle"] = offres.apply(creer_cle, axis=1)
    offres["a_un_salaire"] = offres["salaire_min"].notna()
    offres = offres.sort_values(["a_un_salaire", "date_publication"], ascending=False)
    offres = offres.drop_duplicates(subset="cle", keep="first")
    return offres.drop(columns=["cle", "a_un_salaire"])


def main():
    connexion = sqlite3.connect(BASE)
    offres = pd.read_sql("SELECT * FROM offres", connexion)
    propres = retirer_doublons(offres)
    propres.to_sql("offres_propres", connexion, if_exists="replace", index=False)
    connexion.close()

    print("Offres avant :", len(offres))
    print("Offres après :", len(propres))
    print("Doublons retirés :", len(offres) - len(propres))


if __name__ == "__main__":
    main()