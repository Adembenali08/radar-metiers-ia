"""Tire 32 offres au hasard pour vérifier les compétences à la main."""

import sqlite3
from pathlib import Path

import pandas as pd

DOSSIER = Path(__file__).resolve().parent.parent
BASE = DOSSIER / "data" / "radar.db"
FICHIER = DOSSIER / "data" / "verification.csv"
OFFRES_PAR_COMPETENCE = 8

REQUETE = """
SELECT DISTINCT recherches.competence, offres_propres.titre,
       offres_propres.entreprise, offres_propres.url
FROM offres_propres
JOIN offres_recherches ON offres_recherches.offre_id = offres_propres.id
JOIN recherches ON recherches.id = offres_recherches.recherche_id
WHERE recherches.competence IS NOT NULL
"""

# Si le fichier existe déjà, on s'arrête pour ne pas effacer les réponses déjà saisies
if FICHIER.exists():
    raise SystemExit("Le fichier existe déjà : rien n'a été changé.")

connexion = sqlite3.connect(BASE)
offres = pd.read_sql(REQUETE, connexion)
connexion.close()

# random_state fixe le hasard : on retrouve toujours le même tirage
echantillon = offres.groupby("competence").sample(OFFRES_PAR_COMPETENCE, random_state=1)
echantillon["trouvee"] = ""  # à remplir : oui, non ou expiree

# Le point-virgule et utf-8-sig permettent à Excel de bien ouvrir le fichier
echantillon.to_csv(FICHIER, index=False, sep=";", encoding="utf-8-sig")
print("Offres à vérifier :", len(echantillon))
