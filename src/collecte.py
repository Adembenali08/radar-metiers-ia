"""Collecte des offres Adzuna : une réponse brute enregistrée par recherche."""

import json
import os
import sys
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

DOSSIER = Path(__file__).resolve().parent.parent
DOSSIER_BRUT = DOSSIER / "data" / "raw"
URL = "https://api.adzuna.com/v1/api/jobs/fr/search/1"

METIERS = ["data scientist", "data engineer", "ai engineer", "consultant data"]
COMPETENCES = [None, "python", "sql", "docker", "rag", "junior"]  # None = sans compétence


def chemin_fichier(metier, competence):
    """Exemple : data_scientist__python.json"""
    nom = metier.replace(" ", "_")
    if competence:
        nom += "__" + competence
    return DOSSIER_BRUT / f"{nom}.json"


def recherches_manquantes():
    """Liste les recherches qui ne sont pas encore enregistrées sur le PC."""
    return [
        (metier, competence)
        for metier in METIERS
        for competence in COMPETENCES
        if not chemin_fichier(metier, competence).exists()
    ]


def lire_identifiants():
    """Lit les identifiants Adzuna dans .env, ou s'arrête s'ils manquent."""
    load_dotenv(DOSSIER / ".env")
    identifiants = {
        "app_id": os.getenv("ADZUNA_APP_ID"),
        "app_key": os.getenv("ADZUNA_APP_KEY"),
    }
    if not all(identifiants.values()):
        raise SystemExit(
            "Identifiants manquants : copiez .env.example vers .env, "
            "puis renseignez ADZUNA_APP_ID et ADZUNA_APP_KEY."
        )
    return identifiants


def appeler_api(identifiants, metier, competence):
    """Envoie une recherche à Adzuna et renvoie la réponse."""
    parametres = {
        **identifiants,
        "what_phrase": metier,
        "results_per_page": 50,
    }
    if competence:
        parametres["what_and"] = competence

    # On n'affiche pas l'erreur complète : elle contient la clé
    try:
        reponse = requests.get(URL, params=parametres, timeout=30)
    except requests.RequestException as erreur:
        raise SystemExit(f"Connexion impossible : {type(erreur).__name__}")

    # À la première erreur, on arrête tout pour ne pas gaspiller d'appels
    if reponse.status_code != 200:
        raise SystemExit(f"Arrêt : l'API a répondu avec le code {reponse.status_code}")
    return reponse.json()


def main():
    recherches = recherches_manquantes()
    print("Appels à envoyer :", len(recherches))

    # Sans le mot --envoyer, on affiche seulement ce qui est prévu
    if "--envoyer" not in sys.argv:
        for metier, competence in recherches:
            print(" -", metier, "+", competence or "aucune compétence")
        return

    identifiants = lire_identifiants()
    DOSSIER_BRUT.mkdir(parents=True, exist_ok=True)

    for metier, competence in recherches:
        donnees = appeler_api(identifiants, metier, competence)
        texte = json.dumps(donnees, ensure_ascii=False, indent=2)
        chemin_fichier(metier, competence).write_text(texte, encoding="utf-8")
        print(metier, "+", competence or "aucune compétence", ":", donnees["count"], "offres")
        time.sleep(2)  # petite pause entre deux appels


if __name__ == "__main__":
    main()
