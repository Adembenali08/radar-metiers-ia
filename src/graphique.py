"""Dessine le pourcentage d'offres contenant chaque compétence, par métier."""

import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

DOSSIER = Path(__file__).resolve().parent.parent
BASE = DOSSIER / "data" / "radar.db"
REQUETE = DOSSIER / "sql" / "03_pourcentages.sql"
IMAGE = DOSSIER / "data" / "competences.png"

METIERS = {
    "ai engineer": "AI Engineer",
    "data engineer": "Data Engineer",
    "data scientist": "Data Scientist",
    "consultant data": "Consultant Data",
}
COMPETENCES = {"python": "Python", "sql": "SQL", "docker": "Docker", "rag": "RAG"}

# 1. Lire le résultat de la requête SQL
connexion = sqlite3.connect(BASE)
tableau = pd.read_sql(REQUETE.read_text(encoding="utf-8"), connexion)
connexion.close()

# 2. Dessiner un petit graphique par métier, avec la même échelle partout
figure, zones = plt.subplots(2, 2, figsize=(10, 6), sharex=True, sharey=True)

for zone, (metier, titre) in zip(zones.flat, METIERS.items()):
    lignes = tableau[tableau["metier"] == metier].set_index("competence")
    valeurs = lignes.loc[list(COMPETENCES), "pourcentage"]
    barres = zone.barh(list(COMPETENCES.values()), valeurs, height=0.55, color="#257de0")
    zone.bar_label(barres, fmt="%.0f %%", padding=4, color="#333333")
    zone.set_title(titre, loc="left", fontweight="bold")
    zone.spines[["top", "right", "bottom"]].set_visible(False)
    zone.tick_params(length=0, labelbottom=False)

zones[0, 0].invert_yaxis()  # Python en haut
zones[0, 0].set_xlim(0, 80)

# 3. Ajouter le titre et la source, puis enregistrer l'image
figure.suptitle("Part des offres qui contiennent chaque compétence", x=0.02, ha="left", fontsize=15)
figure.text(
    0.02, 0.01,
    "Source : The Adzuna API, offres en France, décembre 2026. Doublons non retirés.",
    fontsize=9, color="#555555",
)
figure.tight_layout(rect=(0, 0.04, 1, 0.97))
figure.savefig(IMAGE, dpi=150)
print("Image enregistrée :", IMAGE)