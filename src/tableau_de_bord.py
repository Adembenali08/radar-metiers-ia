"""Tableau de bord du Radar des métiers IA."""

import sqlite3
from pathlib import Path
from salaires import salaires_par_metier

import pandas as pd
import streamlit as st

DOSSIER = Path(__file__).resolve().parent.parent
BASE = DOSSIER / "data" / "radar.db"
REQUETE_COMPETENCES = DOSSIER / "sql" / "03_pourcentages.sql"
REQUETE_LIEUX = DOSSIER / "sql" / "05_villes.sql" 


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

st.header("Compétences")
pourcentages = lire(REQUETE_COMPETENCES.read_text(encoding="utf-8"))
metier = st.selectbox("Choisis un métier", sorted(pourcentages["metier"].unique()))
lignes = pourcentages[pourcentages["metier"] == metier]
st.bar_chart(
    lignes,
    x="competence",
    y="pourcentage",
    x_label="",
    y_label="Part des offres (%)",
    horizontal=True,
    sort="-pourcentage",
    color="#257de0",
)
st.caption("Compteurs Adzuna sur le texte complet des annonces. Doublons non retirés.")

st.header("Lieux")
departements = lire(REQUETE_LIEUX.read_text(encoding="utf-8"))
st.bar_chart(
    departements,
    x="departement",
    y="nombre",
    x_label="",
    y_label="Nombre d'offres",
    horizontal=True,
    sort="-nombre",
    color="#257de0",
)
sans_departement = int(offres["departement"].isna().sum())
st.caption(f"Les 10 premiers départements. {sans_departement} offres n'ont pas de département.")

st.header("Salaires")
salaires = salaires_par_metier().reset_index()
st.bar_chart(
    salaires,
    x="metier",
    y="median",
    x_label="",
    y_label="Salaire annuel médian (€)",
    horizontal=True,
    sort="-median",
    color="#257de0",
)
tableau = salaires[["metier", "count", "median"]]
tableau.columns = ["Métier", "Nombre d'offres", "Salaire médian (€)"]
st.dataframe(tableau, hide_index=True)
st.caption(
    "Seulement les offres avec un salaire annuel. Tous niveaux d'expérience : "
    "ce n'est pas le salaire d'un junior."
)