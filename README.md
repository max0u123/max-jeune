# MAX JEUNE Explorer

Trouve où partir en train à 0 € avec l'abonnement MAX JEUNE, à partir de l'open data SNCF.

**[Ouvrir le site](https://TON-PSEUDO.github.io/max-jeune/)**

## Fonctionnalités

- Recherche au départ d'une gare ou vers une gare
- Trois types de voyage : la journée, une ou plusieurs nuits, un aller simple
- Carte de France des destinations, ou carte par temps de trajet
- Résultats sous forme de billets ou de calendrier sur 30 jours
- Trajets directs ou avec une correspondance
- Itinéraire par étapes, de ville en ville
- Filtres : horaires, durée du trajet, temps sur place, jours de départ, week-end
- Favoris enregistrés dans le navigateur
- Bouton « Surprends-moi » pour tirer une destination au hasard

## Fonctionnement

Le site est une page statique, sans serveur ni base de données.

1. `build_tgv.py` télécharge les trains MAX JEUNE disponibles et produit `tgv.json`.
2. `index.html` charge ce fichier et fait tous les calculs dans le navigateur.
3. GitHub Actions relance le script environ toutes les 3 heures, puis republie le site sur GitHub Pages.

| Fichier | Rôle |
| --- | --- |
| `index.html` | Le site : interface, styles et logique |
| `build_tgv.py` | Récupération et préparation des données |
| `.github/workflows/site.yml` | Actualisation et mise en ligne automatiques |

## Lancer le site en local

Il faut Python 3 et `curl`. Aucune bibliothèque à installer.

```bash
git clone https://github.com/TON-PSEUDO/max-jeune.git
cd max-jeune
python3 build_tgv.py .
python3 -m http.server 8000
```

Ouvre ensuite <http://localhost:8000>.

Le script télécharge aussi `all.csv`, `stations.csv` et `fr.geojson` dans le dossier. Ces fichiers et `tgv.json` n'ont pas besoin d'être ajoutés au dépôt.

## Sources des données

- Disponibilités MAX JEUNE : [jeu de données tgvmax, SNCF Open Data](https://data.sncf.com/explore/dataset/tgvmax/)
- Coordonnées des gares : [trainline-eu/stations](https://github.com/trainline-eu/stations)
- Contour de la France : [gregoiredavid/france-geojson](https://github.com/gregoiredavid/france-geojson)

## Limites

- Les places partent vite et les données peuvent avoir quelques heures de retard. Vérifie toujours sur [SNCF Connect](https://www.sncf-connect.com/) avant de t'organiser.
- Une correspondance demande deux réservations séparées.
- Le site ne permet pas de réserver.

Projet personnel et indépendant, sans lien avec la SNCF.
