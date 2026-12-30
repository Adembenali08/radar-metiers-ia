"""Devine à quel métier un texte ressemble le plus.

Mesurer le score :      python src/modele.py
Essayer sur un texte :  python src/modele.py "Python, Spark et Airflow"
"""

import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict
from sklearn.pipeline import make_pipeline

DOSSIER = Path(__file__).resolve().parent.parent
BASE = DOSSIER / "data" / "radar.db"
REQUETE = DOSSIER / "sql" / "08_offres_modele.sql"

# Le nom du métier donnerait la réponse au modèle : on l'enlève des textes.
NOMS_DE_METIERS = re.compile(
    r"data[\s-]*scien\w*|data[\s-]*engineer\w*|\b(?:ai|ia)[\s-]*engineer\w*"
    r"|consultant\w*(?:[·.()\-]\w+)*|ing[ée]nieur\w*|engineer\w*"
    r"|scientist\w*|scientifique\w*",
    re.IGNORECASE,
)


def masquer_metiers(texte):
    """Enlève les noms de métiers d'un texte."""
    return NOMS_DE_METIERS.sub(" ", texte)


def lire_offres():
    """Lit les offres trouvées pour un seul métier."""
    connexion = sqlite3.connect(BASE)
    offres = pd.read_sql(REQUETE.read_text(encoding="utf-8"), connexion)
    connexion.close()
    offres["texte"] = offres["titre"] + " " + offres["description"].fillna("")
    return offres


def creer_modele():
    """TF-IDF transforme le texte en nombres, la régression choisit le métier."""
    return make_pipeline(
        TfidfVectorizer(
            preprocessor=lambda texte: masquer_metiers(texte).lower(),
            ngram_range=(1, 2),
            min_df=2,
            sublinear_tf=True,
        ),
        LogisticRegression(class_weight="balanced", max_iter=1000),
    )


def predire_sans_tricher(offres):
    """Prédit chaque offre avec un modèle qui n'a vu aucune offre de l'entreprise."""
    entreprises = offres["entreprise"].fillna(offres["id"])
    decoupage = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=0)
    return cross_val_predict(
        creer_modele(), offres["texte"], offres["metier"],
        groups=entreprises, cv=decoupage,
    )


def deviner(modele, texte):
    """Renvoie la ressemblance de chaque métier, du plus proche au moins proche."""
    probabilites = modele.predict_proba([texte])[0]
    resultat = pd.Series(probabilites, index=modele.classes_)
    return resultat.sort_values(ascending=False)


def afficher_score(offres):
    predictions = predire_sans_tricher(offres)
    score = accuracy_score(offres["metier"], predictions)
    base = offres["metier"].value_counts(normalize=True).max()
    print(f"Offres : {len(offres)}")
    print(f"Bonnes réponses du modèle : {score:.1%}")
    print(f"En répondant toujours le métier le plus fréquent : {base:.1%}")
    print(classification_report(offres["metier"], predictions))


if __name__ == "__main__":
    offres = lire_offres()
    if len(sys.argv) > 1:
        modele = creer_modele().fit(offres["texte"], offres["metier"])
        print(deviner(modele, " ".join(sys.argv[1:])).map("{:.0%}".format).to_string())
    else:
        afficher_score(offres)
