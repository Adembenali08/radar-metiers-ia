# Radar des métiers IA

Outil de collecte et d'analyse d'offres d'emploi data et IA en France, destiné aux ingénieurs juniors.

Il interroge l'API Adzuna, range les offres dans une base SQLite et affiche les résultats dans un tableau de bord : compétences recherchées, lieux, salaires et part des offres juniors.

**Démo :** [radar-metiers-ia.streamlit.app](https://radar-metiers-ia.streamlit.app) (offres collectées les 29 et 30 décembre 2026)

![Aperçu du tableau de bord](captures/1_apercu.png)

Métiers suivis : AI Engineer, Consultant Data, Data Scientist et Data Engineer.

## Prérequis

- Python 3.12
- Un identifiant et une clé [API Adzuna](https://developer.adzuna.com/signup)

## Installation

```powershell
git clone https://github.com/Adembenali08/radar-metiers-ia.git
cd radar-metiers-ia
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Sous macOS ou Linux, remplacer `.\.venv\Scripts\python.exe` par `.venv/bin/python` et les `\` par des `/`.

## Configuration de la clé API

Copier le modèle :

```powershell
Copy-Item .env.example .env
```

Puis renseigner ses propres identifiants dans `.env` :

```
ADZUNA_APP_ID=votre_identifiant
ADZUNA_APP_KEY=votre_cle
```

Le fichier `.env` est ignoré par Git et ne doit jamais être publié.

## Utilisation

Afficher les recherches prévues, sans appeler l'API :

```powershell
.\.venv\Scripts\python.exe src\collecte.py
```

Lancer la collecte, puis préparer les résultats :

```powershell
.\.venv\Scripts\python.exe src\collecte.py --envoyer
.\.venv\Scripts\python.exe src\base.py
.\.venv\Scripts\python.exe src\nettoyage.py
.\.venv\Scripts\python.exe src\resultats.py
```

La collecte complète envoie 24 appels. Vérifier le quota de son compte Adzuna avant de la lancer. Les réponses déjà enregistrées dans `data/raw` ne sont pas redemandées : vider ce dossier pour actualiser les offres.

Ouvrir le tableau de bord :

```powershell
.\.venv\Scripts\python.exe -m streamlit run src\tableau_de_bord.py
```

Mesurer le score du modèle, puis l'essayer sur un texte :

```powershell
.\.venv\Scripts\python.exe src\modele.py
.\.venv\Scripts\python.exe src\modele.py "Pipelines de données avec Spark et Airflow"
```

Lancer les tests :

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## Organisation du code

| Fichier | Rôle |
|---|---|
| `src/collecte.py` | interroge l'API et garde les réponses brutes |
| `src/base.py` | range les offres dans SQLite |
| `src/nettoyage.py` | retire les doublons |
| `src/salaires.py` | calcule le salaire annuel médian par métier |
| `src/juniors.py` | classe les offres par niveau |
| `src/modele.py` | devine à quel métier un texte ressemble |
| `src/resultats.py` | exporte les totaux affichés par le tableau de bord |
| `src/tableau_de_bord.py` | affiche les résultats avec Streamlit |
| `sql/` | schéma de la base et requêtes d'analyse |

## Méthode

- **Compétences :** l'API tronque les descriptions. La part de chaque compétence compare donc le nombre d'offres trouvées avec et sans ce mot-clé.
- **Doublons :** même titre, même entreprise et même ville.
- **Salaires :** médiane des salaires annuels, moins sensible aux valeurs extrêmes que la moyenne.
- **Juniors :** recherche du mot « junior » dans les annonces, puis classement d'après le titre.
- **Modèle :** TF-IDF et régression logistique, entraînés sur les 499 offres trouvées pour un seul métier. Les noms de métiers sont retirés des textes, et les offres d'une même entreprise ne servent jamais à la fois à l'entraînement et au test. Le modèle retrouve le métier dans environ 53 % des cas, contre 31 % en répondant toujours le plus fréquent.

## Limites

- Le modèle se trompe presque une fois sur deux, surtout pour AI Engineer. Le métier à deviner est celui de la recherche envoyée à l'API, pas une étiquette vérifiée à la main.
- L'API n'a pas de filtre par expérience. Une annonce qui contient « junior » peut viser un profil sénior, d'où le classement par titre.
- Les compétences, lieux et salaires portent sur tous les niveaux d'expérience.
- La collecte garde 50 offres au maximum par recherche : l'échantillon ne représente pas tout le marché.
- Un mot présent dans une annonce n'est pas toujours une compétence exigée.
- La période des salaires n'est pas fournie : elle est estimée à partir du montant.

## Source des données

[The Adzuna API](https://www.adzuna.fr/). Le dépôt contient seulement des totaux, aucune offre individuelle. Toute réutilisation doit respecter les [conditions d'Adzuna](https://developer.adzuna.com/docs/terms_of_service).
