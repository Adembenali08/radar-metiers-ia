"""Calcule le salaire annuel médian par métier."""

import sqlite3
from pathlib import Path

import pandas as pd

DOSSIER = Path(__file__).resolve().parent.parent
BASE = DOSSIER / "data" / "radar.db"
REQUETE = DOSSIER / "sql" / "07_salaires_annuels.sql"


def salaires_par_metier():
    """Renvoie un tableau : métier, nombre d'offres, salaire médian et moyen."""
    connexion = sqlite3.connect(BASE)
    offres = pd.read_sql(REQUETE.read_text(encoding="utf-8"), connexion)
    connexion.close()

    groupes = offres.groupby("metier")["salaire"]
    resultat = groupes.agg(["count", "median", "mean"]).round(0)
    return resultat.sort_values("median", ascending=False)


if __name__ == "__main__":
    print(salaires_par_metier())