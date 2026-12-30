"""Tableau de bord du Radar des métiers IA."""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

RESULTATS = Path(__file__).resolve().parent.parent / "resultats"
BLEU = "#257de0"
GRIS = "#aebccb"
TEXTE = "#1c2733"

METIERS = {
    "ai engineer": "AI Engineer",
    "data engineer": "Data Engineer",
    "data scientist": "Data Scientist",
    "consultant data": "Consultant Data",
}
COMPETENCES = {"python": "Python", "sql": "SQL", "docker": "Docker", "rag": "RAG"}


def lire(nom):
    """Lit un fichier de résultats, par exemple "lieux"."""
    return pd.read_csv(RESULTATS / f"{nom}.csv")


def espacer(nombre):
    """64750 -> "64 750" """
    return f"{nombre:,.0f}".replace(",", " ")


def dessiner_barres(tableau, nom, valeur, unite="", a_mettre_en_avant=None, hauteur=34):
    """Dessine des barres triées, avec la valeur au bout de chaque barre."""
    tableau = tableau.copy()
    tableau["etiquette"] = tableau[valeur].map(espacer) + unite
    couleur = alt.value(BLEU)
    if a_mettre_en_avant:
        couleur = alt.condition(
            alt.datum[nom] == a_mettre_en_avant, alt.value(BLEU), alt.value(GRIS)
        )

    base = alt.Chart(tableau).encode(
        y=alt.Y(f"{nom}:N", sort="-x", title=None, axis=alt.Axis(labelLimit=220)),
        x=alt.X(
            f"{valeur}:Q",
            axis=None,
            scale=alt.Scale(domain=[0, tableau[valeur].max() * 1.45]),
        ),
        tooltip=[alt.Tooltip(f"{nom}:N", title=" "), alt.Tooltip("etiquette:N", title="Valeur")],
    )
    barres = base.mark_bar(size=18, cornerRadiusEnd=4).encode(color=couleur)
    valeurs = base.mark_text(align="left", dx=6, fontSize=13, color=TEXTE).encode(
        text="etiquette:N"
    )
    graphique = (
        (barres + valeurs)
        .properties(height=hauteur * len(tableau))
        .configure_axis(labelFontSize=13, labelColor=TEXTE, labelPadding=8, domain=False, ticks=False)
        .configure_view(strokeWidth=0)
    )
    st.altair_chart(graphique, theme=None)


st.set_page_config(page_title="Radar des métiers IA", layout="wide")

resume = lire("resume").iloc[0]
competences = lire("competences").replace({"metier": METIERS, "competence": COMPETENCES})
salaires = lire("salaires").replace({"metier": METIERS})
niveaux = lire("juniors")
niveaux["niveau"] = niveaux["niveau"].str.capitalize()

st.title("Radar des métiers IA")
st.markdown(
    "Quelles compétences, quels lieux et quels salaires ressortent des offres "
    "data et IA en France, et quelle place y est laissée aux juniors ?"
)

cartes = st.columns(4)
cartes[0].metric("Offres analysées", resume["offres"], border=True)
cartes[1].metric("Métiers suivis", len(METIERS), border=True)
cartes[2].metric("Offres avec un salaire", resume["avec_salaire"], border=True)
date_collecte = pd.to_datetime(resume["date_collecte"]).strftime("%d/%m/%Y")
cartes[3].metric("Date de collecte", date_collecte, border=True)
st.caption(
    "Source : [The Adzuna API](https://www.adzuna.fr/). Tous niveaux d'expérience."
)

gauche, droite = st.columns(2)

with gauche.container(border=True):
    st.subheader("Compétences par métier")
    metier = st.selectbox("Choisir un métier", list(METIERS.values()))
    dessiner_barres(
        competences[competences["metier"] == metier], "competence", "pourcentage", " %"
    )
    st.caption(
        "Part des offres qui contiennent chaque mot. Compteurs Adzuna sur le texte "
        "complet des annonces, doublons non retirés."
    )

with gauche.container(border=True):
    st.subheader("Salaire annuel médian")
    salaires["metier"] += " (" + salaires["count"].astype(str) + " offres)"
    dessiner_barres(salaires, "metier", "median", " €")
    st.caption(
        "Seulement les offres avec un salaire annuel. Tous niveaux d'expérience : "
        "ce n'est pas le salaire d'un junior."
    )

with droite.container(border=True, height="stretch"):
    st.subheader("Où sont les offres ?")
    dessiner_barres(lire("lieux"), "departement", "nombre", hauteur=50)
    st.caption(
        f"Les 10 premiers départements. {resume['sans_departement']} offres "
        "n'ont pas de département."
    )

with st.container(border=True):
    st.subheader("Et les juniors ?")
    st.markdown(
        f"**{niveaux['nombre'].sum()} offres** contiennent le mot « junior » dans leur "
        "texte. Mais que dit leur titre ?"
    )
    dessiner_barres(niveaux, "niveau", "nombre", a_mettre_en_avant="Junior")
    st.caption(
        "Niveau repéré grâce aux mots du titre. Certaines offres concernent d'autres "
        "métiers, comme développeur ou chef de projet."
    )

with st.container(border=True):
    st.subheader("Limites")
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
