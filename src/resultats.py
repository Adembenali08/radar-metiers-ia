"""Enregistre les résultats du tableau de bord, sans aucune offre individuelle."""

import sqlite3
from pathlib import Path

import pandas as pd

from juniors import compter_niveaux
from salaires import salaires_par_metier

DOSSIER = Path(__file__).resolve().parent.parent
BASE = DOSSIER / "data" / "radar.db"
RESULTATS = DOSSIER / "resultats"

REQUETE_RESUME = """
SELECT COUNT(*) AS offres,
       COUNT(salaire_min) AS avec_salaire,
       SUM(salaire_min >= 10000) AS salaires_annuels,
       COUNT(*) - COUNT(departement) AS sans_departement,
       (SELECT MAX(date_collecte) FROM recherches) AS date_collecte
FROM offres_propres
"""


def lire_requete(nom):
    """Lit une requête du dossier sql."""
    return (DOSSIER / "sql" / nom).read_text(encoding="utf-8")


def main():
    connexion = sqlite3.connect(BASE)
    tableaux = {
        "resume": pd.read_sql(REQUETE_RESUME, connexion),
        "competences": pd.read_sql(lire_requete("03_pourcentages.sql"), connexion),
        "lieux": pd.read_sql(lire_requete("05_villes.sql"), connexion),
        "salaires": salaires_par_metier().reset_index(),
        "juniors": compter_niveaux(),
    }
    connexion.close()

    RESULTATS.mkdir(exist_ok=True)
    for nom, tableau in tableaux.items():
        tableau.to_csv(RESULTATS / f"{nom}.csv", index=False)
        print(nom, ":", len(tableau), "lignes")


if __name__ == "__main__":
    main()