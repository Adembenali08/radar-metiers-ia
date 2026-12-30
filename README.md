# Radar des métiers IA

Quelles compétences, quels lieux et quels salaires ressortent des offres data et IA en France, et quelle place y est laissée aux juniors ?

Métiers étudiés : AI Engineer, Consultant Data, Data Scientist et Data Engineer.

## Statut

Tableau de bord en ligne : [radar-metiers-ia.streamlit.app](https://radar-metiers-ia.streamlit.app)

Offres collectées les 29 et 30 décembre 2026.
## Fonctionnement

1. `collecte.py` interroge l'API Adzuna et garde chaque réponse brute.
2. `base.py` range les offres dans une base SQLite.
3. `nettoyage.py` retire les doublons dans une table à part.
4. `salaires.py` et `juniors.py` font les analyses, avec les requêtes du dossier `sql`.
5. `tableau_de_bord.py` affiche les résultats avec Streamlit.

## Installation

Il faut Python 3.12 et des identifiants [Adzuna](https://developer.adzuna.com/).

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Créer un fichier `.env` à la racine :

```
ADZUNA_APP_ID=votre_identifiant
ADZUNA_APP_KEY=votre_cle
```

## Utilisation

La collecte envoie 24 appels à l'API. Sans `--envoyer`, elle affiche seulement ce qui est prévu.

```powershell
.\.venv\Scripts\python.exe src\collecte.py --envoyer
.\.venv\Scripts\python.exe src\base.py
.\.venv\Scripts\python.exe src\nettoyage.py
.\.venv\Scripts\python.exe src\resultats.py
.\.venv\Scripts\python.exe -m streamlit run src\tableau_de_bord.py
```

Lancer les tests :

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## Choix de méthode

- **Compétences :** l'API coupe les descriptions. Je compare donc le nombre d'offres trouvées avec et sans chaque compétence.
- **Doublons :** même titre, même entreprise et même ville.
- **Salaires :** médiane des salaires annuels, moins sensible aux valeurs extrêmes que la moyenne.
- **Juniors :** le niveau est repéré avec les mots du titre.

## Limites

- 50 offres au maximum par recherche : l'échantillon ne représente pas tout le marché.
- Un mot présent dans une annonce n'est pas toujours une compétence exigée.
- Beaucoup d'offres n'affichent pas de salaire, et la période est estimée à partir du montant.
- Les compteurs par compétence contiennent des doublons.

## Source

Données : [The Adzuna API](https://www.adzuna.fr/). Les offres collectées ne sont pas publiées dans ce dépôt.