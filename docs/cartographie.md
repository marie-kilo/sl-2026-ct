# Cartographie de la base GTFS

Ce document est généré automatiquement à partir de la base PostgreSQL.

## Table `agency`

### Rôle

Décrit les agences de transport dont les services sont présents dans le jeu de données.

### Colonnes clés

`agency_id`, `agency_name`

### Volumétrie

**7 ligne(s)**

### Colonnes

| Colonne | Type PostgreSQL | NULL autorisé |
|---|---|---|
| `agency_id` | `text` | NO |
| `agency_name` | `text` | NO |
| `agency_url` | `text` | YES |
| `agency_timezone` | `text` | YES |

### Qualité et particularités

- Aucun doublon détecté sur `agency_id`.

## Table `calendar`

### Rôle

Définit les jours habituels de circulation des services sur une période donnée.

### Colonnes clés

`service_id`, `start_date`, `end_date`

### Volumétrie

**858 ligne(s)**

### Colonnes

| Colonne | Type PostgreSQL | NULL autorisé |
|---|---|---|
| `service_id` | `text` | NO |
| `monday` | `smallint` | YES |
| `tuesday` | `smallint` | YES |
| `wednesday` | `smallint` | YES |
| `thursday` | `smallint` | YES |
| `friday` | `smallint` | YES |
| `saturday` | `smallint` | YES |
| `sunday` | `smallint` | YES |
| `start_date` | `date` | YES |
| `end_date` | `date` | YES |

### Qualité et particularités

- 0 période(s) avec `start_date` > `end_date`. Période couverte : 2026-08-17 à 2026-09-18.
- Aucun doublon détecté sur `service_id`.

## Table `calendar_dates`

### Rôle

Définit les exceptions au calendrier habituel, comme l'ajout ou la suppression d'un service à une date précise.

### Colonnes clés

`service_id`, `date`, `exception_type`

### Volumétrie

**2 603 ligne(s)**

### Colonnes

| Colonne | Type PostgreSQL | NULL autorisé |
|---|---|---|
| `service_id` | `text` | YES |
| `date` | `date` | YES |
| `exception_type` | `smallint` | YES |

### Qualité et particularités

- Aucun doublon détecté sur la combinaison `service_id`, `date`.

## Table `routes`

### Rôle

Décrit les lignes de transport et le mode de transport associé à chaque ligne.

### Colonnes clés

`route_id`, `agency_id`, `route_short_name`, `route_type`

### Volumétrie

**38 ligne(s)**

### Colonnes

| Colonne | Type PostgreSQL | NULL autorisé |
|---|---|---|
| `route_id` | `text` | NO |
| `agency_id` | `text` | YES |
| `route_short_name` | `text` | YES |
| `route_long_name` | `text` | YES |
| `route_type` | `integer` | YES |

### Qualité et particularités

- Types de lignes observés : type 0 : 17, type 1 : 16, type 2 : 5.
- Aucun doublon détecté sur `route_id`.

## Table `stop_times`

### Rôle

Décrit les horaires d'arrivée et de départ aux arrêts pour chaque trajet.

### Colonnes clés

`trip_id`, `stop_id`, `stop_sequence`, `arrival_time`, `departure_time`

### Volumétrie

**2 219 678 ligne(s)**

### Colonnes

| Colonne | Type PostgreSQL | NULL autorisé |
|---|---|---|
| `trip_id` | `text` | NO |
| `stop_id` | `text` | YES |
| `arrival_time` | `text` | YES |
| `departure_time` | `text` | YES |
| `stop_sequence` | `integer` | NO |

### Qualité et particularités

- Particularité GTFS : 62892 horaire(s) d'arrivée et 63152 horaire(s) de départ ont une heure supérieure ou égale à 24. Les heures maximales observées sont 26 pour les arrivées et 26 pour les départs. Ces valeurs sont autorisées par le format GTFS.
- Composantes horaires invalides : 0 arrivée(s) et 0 départ(s).
- Aucun doublon détecté sur la combinaison `trip_id`, `stop_sequence`.

## Table `stops`

### Rôle

Décrit les arrêts et stations du réseau ainsi que leurs coordonnées géographiques.

### Colonnes clés

`stop_id`, `stop_name`, `stop_lat`, `stop_lon`, `location_type`, `parent_station`

### Volumétrie

**2 396 ligne(s)**

### Colonnes

| Colonne | Type PostgreSQL | NULL autorisé |
|---|---|---|
| `stop_id` | `text` | NO |
| `stop_name` | `text` | YES |
| `stop_lat` | `double precision` | YES |
| `stop_lon` | `double precision` | YES |
| `location_type` | `integer` | YES |
| `parent_station` | `text` | YES |

### Qualité et particularités

- Valeurs NULL : colonne `parent_station` : 771 valeur(s) NULL.
- Coordonnées géographiques : 0 latitude(s) hors [-90, 90] et 0 longitude(s) hors [-180, 180].
- Types de lieux observés : type 0 : 1625, type 1 : 771.
- Les 771 station(s) avec `location_type=1` ont `parent_station` à NULL. Cette situation est cohérente avec la structure GTFS : une station principale n'a pas besoin de station parente.
- Aucun doublon détecté sur `stop_id`.

## Table `transfers`

### Rôle

Décrit les règles de correspondance entre les arrêts et le temps minimal nécessaire pour certaines correspondances.

### Colonnes clés

`from_stop_id`, `to_stop_id`, `transfer_type`, `min_transfer_time`

### Volumétrie

**3 441 ligne(s)**

### Colonnes

| Colonne | Type PostgreSQL | NULL autorisé |
|---|---|---|
| `from_stop_id` | `text` | YES |
| `to_stop_id` | `text` | YES |
| `transfer_type` | `smallint` | YES |
| `min_transfer_time` | `integer` | YES |

### Qualité et particularités

- Types de correspondance observés : type 2 : 3441.
- `min_transfer_time` : 0 valeur(s) NULL, 0 valeur(s) négative(s), minimum 120 s, maximum 1020 s.
- Aucun doublon détecté sur la combinaison `from_stop_id`, `to_stop_id`, `transfer_type`, `min_transfer_time`.

## Table `trips`

### Rôle

Décrit les trajets réalisés sur les différentes lignes et les services auxquels ils appartiennent.

### Colonnes clés

`trip_id`, `route_id`, `service_id`, `trip_headsign`, `direction_id`

### Volumétrie

**103 914 ligne(s)**

### Colonnes

| Colonne | Type PostgreSQL | NULL autorisé |
|---|---|---|
| `trip_id` | `text` | NO |
| `route_id` | `text` | YES |
| `service_id` | `text` | YES |
| `trip_headsign` | `text` | YES |
| `direction_id` | `smallint` | YES |

### Qualité et particularités

- Aucun doublon détecté sur `trip_id`.

# Synthèse détaillée de la qualité

## Valeurs NULL

- `stops.parent_station` : 771 valeur(s) NULL.

### Particularité de `stops.parent_station`

- `location_type=0`, `parent_station=RENSEIGNE` : 1 625 ligne(s).
- `location_type=1`, `parent_station=NULL` : 771 ligne(s).

Les valeurs NULL de `parent_station` pour les stations de `location_type=1` sont cohérentes avec la structure GTFS : une station principale n'a pas besoin de station parente.

## Doublons

- `agency.agency_id` : aucun doublon détecté.
- `calendar.service_id` : aucun doublon détecté.
- `routes.route_id` : aucun doublon détecté.
- `stops.stop_id` : aucun doublon détecté.
- `trips.trip_id` : aucun doublon détecté.
- `calendar_dates` sur `service_id`, `date` : aucun doublon détecté.
- `stop_times` sur `trip_id`, `stop_sequence` : aucun doublon détecté.
- `transfers` sur `from_stop_id`, `to_stop_id`, `transfer_type`, `min_transfer_time` : aucun doublon détecté.

## Valeurs aberrantes et contrôles de domaine

### Coordonnées géographiques

- Latitudes hors `[-90, 90]` : 0.
- Longitudes hors `[-180, 180]` : 0.

### Types de lignes

- `route_type=0` : 17 ligne(s).
- `route_type=1` : 16 ligne(s).
- `route_type=2` : 5 ligne(s).

Les valeurs observées correspondent aux modes présents dans ce jeu de données GTFS.

### Types de lieux

- `location_type=0` : 1 625 ligne(s).
- `location_type=1` : 771 ligne(s).

### Correspondances

- `transfer_type=2` : 3 441 ligne(s).
- `min_transfer_time` NULL : 0.
- `min_transfer_time` négatif : 0.
- Temps minimal observé : 120 secondes.
- Temps maximal observé : 1 020 secondes.

### Cohérence des périodes de service

- Périodes avec `start_date > end_date` : 0.
- Date de début la plus ancienne : 2026-08-17.
- Date de fin la plus éloignée : 2026-09-18.

## Particularité des horaires GTFS

- `arrival_time` avec heure >= 24 : 62 892.
- `departure_time` avec heure >= 24 : 63 152.
- Heure maximale d'arrivée : 26.
- Heure maximale de départ : 26.

**Interprétation :** ces horaires peuvent sembler aberrants, mais ils sont normaux en GTFS. Une heure supérieure ou égale à 24 permet de représenter un service qui continue après minuit tout en restant rattaché au même jour de service.

### Validité des minutes et secondes

- `arrival_time` avec minutes ou secondes invalides : 0.
- `departure_time` avec minutes ou secondes invalides : 0.

