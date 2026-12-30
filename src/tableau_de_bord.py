"""Tableau de bord du Radar des métiers IA."""

import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

BASE = Path(__file__).resolve().parent.parent / "data" / "radar.db"


def lire(requete):
    """Exécute une requête SQL et renvoie un tableau pandas."""
    connexion = sqlite3.connect(BASE)
    tableau = pd.read_sql(requete, connexion)
    connexion.close()
    return tableau


st.title("Radar des métiers IA")
st.write(
    "Quelles compétences, quels lieux et quels salaires ressortent des offres "
    "data et IA en France, et quelle place y est laissée aux juniors ?"
)

offres = lire("SELECT * FROM offres_propres")
date_collecte = lire("SELECT MAX(date_collecte) AS jour FROM recherches")["jour"][0]

gauche, milieu, droite = st.columns(3)
gauche.metric("Offres analysées", len(offres))
milieu.metric("Avec un salaire", int(offres["salaire_min"].notna().sum()))
droite.metric("Date de collecte", date_collecte)

st.caption("Source : The Adzuna API. Tous niveaux d'expérience.")