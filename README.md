# Cartographier la base et produire un jeu de données documenté

Ce projet réalise une cartographie d'une base PostgreSQL contenant des données GTFS et produit un jeu de données ciblé, documenté et réutilisable.

## Objectifs

Le projet permet de :

- cartographier automatiquement la structure de la base PostgreSQL ;
- récupérer les tables, les colonnes, les types et les volumes ;
- effectuer plusieurs contrôles de qualité ;
- documenter les particularités des données GTFS ;
- extraire un jeu de données ciblé ;
- exporter ce jeu de données en CSV et en Parquet ;
- générer un dictionnaire de données ;
- permettre la régénération automatique des livrables.

## Source des données

La source est une base PostgreSQL distante contenant des données au format GTFS.

La connexion à la base est configurée avec la variable d'environnement :

`DATABASE_URL`

Les identifiants de connexion ne sont pas stockés dans le dépôt Git.

## Cartographie de la base

La cartographie est générée automatiquement dans :

`docs/cartographie.md`

Elle contient pour chaque table :

- son rôle ;
- ses colonnes clés ;
- sa volumétrie ;
- ses colonnes ;
- les types PostgreSQL ;
- la nullabilité ;
- des constats de qualité ;
- les particularités observées.

Les informations sur les tables et les colonnes sont récupérées directement depuis PostgreSQL grâce à :

- `information_schema.tables`
- `information_schema.columns`

La volumétrie est également calculée automatiquement pour chaque table.

La cartographie contient plusieurs contrôles de qualité :

- valeurs NULL ;
- doublons sur les identifiants logiques ;
- doublons sur certaines combinaisons de colonnes ;
- coordonnées géographiques hors domaine ;
- cohérence des périodes de service ;
- contrôle des temps de correspondance ;
- contrôle de certains domaines de valeurs GTFS ;
- contrôle du format des horaires.

### Particularités observées

Certaines valeurs peuvent sembler anormales sans être réellement aberrantes.

Par exemple, dans la table `stops`, les stations avec `location_type=1` ont `parent_station` à NULL. Cette situation est cohérente avec la structure GTFS : une station principale n'a pas besoin de station parente.

Une autre particularité importante concerne les horaires GTFS.

Des horaires comme :

`25:30:00`

peuvent sembler aberrants, mais ils sont valides en GTFS.

Une heure supérieure ou égale à 24 permet de représenter un service qui continue après minuit tout en restant associé au même jour de service.

Dans les données analysées, des horaires allant jusqu'à l'heure `26` ont été observés.

## Jeu de données extrait

### Cas d'usage

Le jeu de données cible contient les arrêts des lignes GTFS de type tram avec leur ligne et leurs coordonnées géographiques.

L'extraction utilise les tables :

`routes` → `trips` → `stop_times` → `stops`

Le filtre utilisé est :

```sql
WHERE route.route_type = 0
```

Le jeu extrait contient les colonnes suivantes :

- `route_id`
- `route_short_name`
- `stop_id`
- `stop_name`
- `stop_lat`
- `stop_lon`

La requête utilise `DISTINCT` afin d'éviter de répéter un même arrêt pour chaque trajet qui le dessert.

L'extrait contient actuellement 580 lignes. Ce nombre peut évoluer si les données présentes dans la base PostgreSQL changent.

## Formats d'export

Le jeu de données est généré dans deux formats :

- `data/tram_stops.csv`
- `data/tram_stops.parquet`

Ces fichiers ne sont pas ajoutés au dépôt Git.

Ils sont reconstruits automatiquement à partir de la base PostgreSQL lors de l'exécution du projet.

## Dictionnaire de données

Le dictionnaire de données est généré automatiquement dans :

`docs/dictionnaire_donnees.md`

Pour chaque colonne, il indique :

- le nom ;
- le type ;
- l'unité ou le domaine de valeurs ;
- la source ;
- la description ;
- la fraîcheur des données.

La date et l'heure d'extraction sont ajoutées automatiquement lors de chaque génération.

Le dictionnaire permet à une personne qui ne connaît pas la structure de la base GTFS de comprendre précisément le contenu du jeu de données extrait.

## Fraîcheur des données

La fraîcheur du jeu de données correspond à la date et à l'heure auxquelles l'extraction est réalisée depuis la base PostgreSQL.

Cette information est générée automatiquement lors de l'exécution du projet et enregistrée dans le dictionnaire de données.

Une nouvelle exécution du projet produit donc une nouvelle date d'extraction correspondant aux données récupérées à ce moment-là.

## RGPD

Le jeu de données extrait ne contient aucune donnée personnelle.

Il contient uniquement des informations liées :

- aux lignes de transport ;
- aux arrêts ;
- aux identifiants GTFS ;
- aux coordonnées géographiques des arrêts.

Il n'y a donc pas de problématique particulière liée aux données personnelles dans cet extrait.

## Installation

Créer un environnement virtuel Python.

Sous Windows :

```bash
python -m venv env
```

Activer l'environnement :

```bash
env\Scripts\activate
```

Installer ensuite les dépendances :

```bash
pip install -r requirements.txt
```

Le fichier `requirements.txt` contient :

```text
pandas==3.0.5
psycopg2-binary==2.9.9
pyarrow==25.0.1
python-dotenv==1.0.1
ruff==0.6.4
```

## Configuration

Créer un fichier `.env` à la racine du projet.

Exemple :

```text
DATABASE_URL=postgresql://user:password@host:port/database
```

Le fichier `.env` contient les informations sensibles de connexion et ne doit pas être ajouté au dépôt Git.

Un fichier `.env.example` peut être fourni avec uniquement la structure attendue :

```text
DATABASE_URL=postgresql://user:password@host:port/database
```

## Régénération des livrables

Depuis la racine du projet, exécuter :

```bash
python main.py
```

Cette commande génère automatiquement :

- `docs/cartographie.md`
- `docs/dictionnaire_donnees.md`
- `data/tram_stops.csv`
- `data/tram_stops.parquet`

Le terminal affiche également :

- le chemin de la cartographie ;
- le chemin du fichier CSV ;
- le chemin du fichier Parquet ;
- le chemin du dictionnaire de données ;
- le nombre de lignes extraites ;
- la date et l'heure d'extraction.

Ainsi, le formateur peut reconstruire les livrables à partir du dépôt sans avoir besoin des fichiers CSV et Parquet préalablement générés.

## Réutilisabilité du jeu de données

Le jeu extrait est réutilisable par une personne qui n'a jamais vu la base car :

- le cas d'usage est clairement défini ;
- les colonnes ont des noms explicites ;
- la source des données est indiquée ;
- la fraîcheur est documentée ;
- les formats CSV et Parquet sont standards ;
- le dictionnaire de données décrit précisément chaque colonne ;
- la procédure de régénération est documentée.

Sans le dictionnaire de données, un utilisateur pourrait lire les valeurs présentes dans les fichiers, mais plusieurs informations lui manqueraient.

Il pourrait notamment avoir des difficultés à comprendre :

- la signification exacte de `route_id` ;
- la signification exacte de `stop_id` ;
- la provenance des différentes colonnes ;
- l'unité de `stop_lat` et `stop_lon` ;
- le domaine valide des coordonnées ;
- la date à laquelle les données ont été extraites.

Le dictionnaire apporte donc le contexte nécessaire pour exploiter correctement le jeu de données sans connaître au préalable la structure de la base GTFS.

## Pourquoi exporter en Parquet en plus du CSV ?

### CSV

Le CSV est un format texte simple et largement supporté.

Il est facilement lisible avec :

- un éditeur de texte ;
- Excel ou LibreOffice Calc ;
- Python ;
- de nombreux outils de traitement de données.

Le CSV est adapté :

- aux petits jeux de données ;
- aux échanges simples ;
- à la consultation manuelle ;
- aux cas où la lisibilité humaine est importante.

Cependant, il présente plusieurs limites :

- il ne conserve pas nativement les types de données ;
- il peut devenir volumineux ;
- les types doivent souvent être réinterprétés lors de la lecture ;
- il est moins efficace pour les traitements analytiques sur des volumes importants.

### Parquet

Parquet est un format binaire orienté colonnes.

Il est particulièrement adapté :

- aux traitements Data Engineering ;
- aux volumes importants ;
- aux traitements analytiques ;
- aux cas où seules certaines colonnes doivent être lues ;
- au stockage plus efficace grâce à la compression ;
- à la conservation d'un schéma de types.

Le CSV suffit donc pour une consultation simple, un petit jeu de données ou un échange facile entre utilisateurs.

Parquet devient plus intéressant lorsque le volume augmente ou lorsque les données sont utilisées dans des traitements analytiques et des pipelines Data Engineering.

## Qualité du code

Le projet respecte plusieurs bonnes pratiques :

- utilisation d'une variable d'environnement pour la connexion PostgreSQL ;
- absence d'identifiants sensibles dans le code ;
- fermeture des connexions PostgreSQL ;
- requêtes SQL avec colonnes explicites ;
- utilisation de `JOIN ... ON` explicites ;
- séparation des responsabilités entre connexion, cartographie et extraction ;
- génération automatique des documents ;
- génération automatique des exports ;
- docstrings sur les fonctions ;
- contrôle du code avec Ruff.

Pour vérifier le code :

```bash
ruff check .
```

Pour vérifier le formatage :

```bash
ruff format --check .
```

## Structure du projet

```text
sl-2026-ct/
├── data/
│   ├── tram_stops.csv
│   └── tram_stops.parquet
│
├── docs/
│   ├── cartographie.md
│   └── dictionnaire_donnees.md
│
├── src/
│   ├── __init__.py
│   ├── cartographie.py
│   ├── connexion.py
│   └── extraction.py
│
├── .env
├── .env.example
├── .gitignore
├── main.py
├── pyproject.toml
├── README.md
└── requirements.txt
```

Les fichiers :

- `data/tram_stops.csv`
- `data/tram_stops.parquet`

sont générés localement et ne doivent pas être ajoutés au dépôt Git.

Les documents :

- `docs/cartographie.md`
- `docs/dictionnaire_donnees.md`

constituent les livrables documentaires du projet.

## Livrables

Le projet produit les livrables suivants :

1. une cartographie lisible de la base :
   - `docs/cartographie.md`

2. un jeu de données ciblé en CSV :
   - `data/tram_stops.csv`

3. le même jeu de données au format Parquet :
   - `data/tram_stops.parquet`

4. un dictionnaire de données :
   - `docs/dictionnaire_donnees.md`

5. ce README, qui explique :
   - le contenu du projet ;
   - la source des données ;
   - la fraîcheur ;
   - le cas d'usage ;
   - la réutilisabilité ;
   - les formats CSV et Parquet ;
   - la procédure de régénération.