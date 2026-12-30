-- Une ligne par offre d'emploi
CREATE TABLE IF NOT EXISTS offres (
    id               TEXT PRIMARY KEY,
    titre            TEXT NOT NULL,
    entreprise       TEXT,
    ville            TEXT NOT NULL,
    departement      TEXT,
    region           TEXT,
    description      TEXT,
    salaire_min      REAL,
    salaire_max      REAL,
    date_publication TEXT NOT NULL,
    url              TEXT NOT NULL
);

-- Une ligne par recherche envoyée à Adzuna
CREATE TABLE IF NOT EXISTS recherches (
    id            INTEGER PRIMARY KEY,
    metier        TEXT NOT NULL,
    competence    TEXT,
    nombre_offres INTEGER NOT NULL,
    date_collecte TEXT NOT NULL
);

-- Le lien entre les deux : quelle offre est sortie dans quelle recherche
CREATE TABLE IF NOT EXISTS offres_recherches (
    offre_id     TEXT NOT NULL,
    recherche_id INTEGER NOT NULL,
    PRIMARY KEY (offre_id, recherche_id),
    FOREIGN KEY (offre_id) REFERENCES offres (id),
    FOREIGN KEY (recherche_id) REFERENCES recherches (id)
);