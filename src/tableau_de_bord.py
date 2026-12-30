"""Tableau de bord du Radar des métiers IA."""

from pathlib import Path

import pandas as pd
import streamlit as st

RESULTATS = Path(__file__).resolve().parent.parent / "resultats"


def lire(nom):
    """Lit un fichier de résultats, par exemple "lieux"."""
    return pd.read_csv(RESULTATS / f"{nom}.csv")


def dessiner_barres(tableau, x, y, titre_axe):
    """Dessine des barres horizontales, de la plus grande à la plus petite."""
    st.bar_chart(
        tableau,
        x=x,
        y=y,
        x_label="",
        y_label=titre_axe,
        horizontal=True,
        sort=f"-{y}",
        color="#257de0",
    )


resume = lire("resume").iloc[0]

st.title("Radar des métiers IA")
st.write(
    "Quelles compétences, quels lieux et quels salaires ressortent des offres "
    "data et IA en France, et quelle place y est laissée aux juniors ?"
)
gauche, milieu, droite = st.columns(3)
gauche.metric("Offres analysées", resume["offres"])
milieu.metric("Avec un salaire", resume["avec_salaire"])
droite.metric("Date de collecte", resume["date_collecte"])
st.caption(
    "Source : [The Adzuna API](https://www.adzuna.fr/). Tous niveaux d'expérience."
)

st.header("Compétences")
competences = lire("competences")
metier = st.selectbox("Choisis un métier", sorted(competences["metier"].unique()))
lignes = competences[competences["metier"] == metier]
dessiner_barres(lignes, "competence", "pourcentage", "Part des offres (%)")
st.caption("Compteurs Adzuna sur le texte complet des annonces. Doublons non retirés.")

st.header("Lieux")
dessiner_barres(lire("lieux"), "departement", "nombre", "Nombre d'offres")
st.caption(
    f"Les 10 premiers départements. {resume['sans_departement']} offres "
    "n'ont pas de département."
)

st.header("Salaires")
salaires = lire("salaires")
dessiner_barres(salaires, "metier", "median", "Salaire annuel médian (€)")
tableau = salaires[["metier", "count", "median"]]
tableau.columns = ["Métier", "Nombre d'offres", "Salaire médian (€)"]
st.dataframe(tableau, hide_index=True)
st.caption(
    "Source : [The Adzuna API](https://www.adzuna.fr/). Tous niveaux d'expérience."
)

st.header("Et les juniors ?")
niveaux = lire("juniors")
st.write(
    f"{niveaux['nombre'].sum()} offres contiennent le mot « junior » dans leur texte. "
    "Mais que dit leur titre ?"
)
dessiner_barres(niveaux, "niveau", "nombre", "Nombre d'offres")
st.caption(
    "Seulement les offres avec un salaire annuel. Tous niveaux d'expérience : "
    "ce n'est pas le salaire d'un junior."
)

st.header("Salaires")
salaires = lire("salaires")
dessiner_barres(salaires, "metier", "median", "Salaire annuel médian (€)")
tableau = salaires[["metier", "count", "median"]]
tableau.columns = ["Métier", "Nombre d'offres", "Salaire médian (€)"]
st.dataframe(tableau, hide_index=True)
st.caption(
    "Seulement les offres avec un salaire annuel. Tous niveaux d'expérience : "
    "ce n'est pas le salaire d'un junior."
)

st.header("Et les juniors ?")
niveaux = lire("juniors")
st.write(
    f"{niveaux['nombre'].sum()} offres contiennent le mot « junior » dans leur texte. "
    "Mais que dit leur titre ?"
)
dessiner_barres(niveaux, "niveau", "nombre", "Nombre d'offres")
st.caption(
    "Niveau repéré grâce aux mots du titre. Certaines offres concernent d'autres "
    "métiers, comme développeur ou chef de projet."
)
st.markdown(
    f"""
- **Échantillon :** 50 offres au maximum par recherche, et la plupart des recherches
  demandaient une compétence précise. Ces offres ne représentent pas tout le marché.
- **Compétences :** un mot présent dans l'annonce n'est pas toujours exigé.
- **Salaires :** {resume['salaires_annuels']} offres sur {resume['offres']} ont un salaire
  annuel. Adzuna ne donne pas la période : elle est estimée à partir du montant.
- **Doublons :** même titre, même entreprise et même ville. Il peut en rester quelques-uns.
"""
)