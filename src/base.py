"""Range les réponses brutes d'Adzuna dans la base SQLite."""

import json
import sqlite3
from datetime import date
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent.parent
DOSSIER_BRUT = DOSSIER / "data" / "raw"
SCHEMA = DOSSIER / "sql" / "schema.sql"
BASE = DOSSIER / "data" / "radar.db"


def lire_nom(fichier):
    """data_scientist__python.json -> ("data scientist", "python")"""
    metier, _, competence = fichier.stem.partition("__")
    return metier.replace("_", " "), competence or None


def ajouter_recherche(connexion, fichier, nombre_offres):
    """Ajoute une recherche et renvoie son numéro."""
    metier, competence = lire_nom(fichier)
    # La date du fichier est la date de la collecte
    date_collecte = date.fromtimestamp(fichier.stat().st_mtime).isoformat()
    curseur = connexion.execute(
        "INSERT INTO recherches (metier, competence, nombre_offres, date_collecte) "
        "VALUES (?, ?, ?, ?)",
        (metier, competence, nombre_offres, date_collecte),
    )
    return curseur.lastrowid


def lire_lieu(offre):
    """["France", "Ile-de-France", "Paris"] -> ("Ile-de-France", "Paris")"""
    zones = offre["location"].get("area", [])
    region = zones[1] if len(zones) > 1 else None
    departement = zones[2] if len(zones) > 2 else None
    return region, departement


def ajouter_offre(connexion, offre, recherche_id):
    """Ajoute une offre si elle est nouvelle, puis son lien avec la recherche."""
    region, departement = lire_lieu(offre)
    connexion.execute(
        "INSERT INTO offres VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) "
        "ON CONFLICT (id) DO NOTHING",
        (
            offre["id"],
            offre["title"],
            offre["company"].get("display_name"),
            offre["location"]["display_name"],
            departement,
            region,
            offre["description"],
            offre.get("salary_min"),  # .get renvoie None si le salaire manque
            offre.get("salary_max"),
            offre["created"],
            offre["redirect_url"],
        ),
    )
    connexion.execute(
        "INSERT INTO offres_recherches VALUES (?, ?)", (offre["id"], recherche_id)
    )


def main():
    # On repart de zéro à chaque fois : les fichiers bruts restent la référence
    BASE.unlink(missing_ok=True)
    connexion = sqlite3.connect(BASE)
    connexion.execute("PRAGMA foreign_keys = ON")  # désactivé par défaut dans SQLite
    connexion.executescript(SCHEMA.read_text(encoding="utf-8"))

    for fichier in sorted(DOSSIER_BRUT.glob("*.json")):
        if fichier.stem.endswith("__junior"):
            continue  # ces offres sont étudiées à part
        donnees = json.loads(fichier.read_text(encoding="utf-8"))
        recherche_id = ajouter_recherche(connexion, fichier, donnees["count"])
        for offre in donnees["results"]:
            ajouter_offre(connexion, offre, recherche_id)
    connexion.commit()

    for table in ["offres", "recherches", "offres_recherches"]:
        nombre = connexion.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(table, ":", nombre, "lignes")
    connexion.close()


if __name__ == "__main__":
    main()