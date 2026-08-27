# Dictionnaire de données

## Jeu de données

**Nom :** Arrêts des lignes GTFS de type tram avec leur ligne et leurs coordonnées.

**Date d'extraction :** 2026-08-27T16:17:33+02:00

**Source :** base PostgreSQL contenant les données GTFS.

**Données personnelles :** aucune donnée personnelle n'est présente dans cet extrait.

## Colonnes

| Colonne | Type | Unité ou domaine | Source | Description | Fraîcheur |
|---|---|---|---|---|---|
| `route_id` | texte | Identifiant GTFS de ligne | `public.routes.route_id` | Identifiant de la ligne de transport. | 2026-08-27T16:17:33+02:00 |
| `route_short_name` | texte | Nom court de ligne | `public.routes.route_short_name` | Nom court de la ligne utilisé pour identifier le service auprès des voyageurs. | 2026-08-27T16:17:33+02:00 |
| `stop_id` | texte | Identifiant GTFS d'arrêt | `public.stops.stop_id` | Identifiant de l'arrêt ou du point d'arrêt. | 2026-08-27T16:17:33+02:00 |
| `stop_name` | texte | Nom d'arrêt | `public.stops.stop_name` | Nom de l'arrêt affiché aux voyageurs. | 2026-08-27T16:17:33+02:00 |
| `stop_lat` | nombre décimal | Degrés, intervalle [-90, 90] | `public.stops.stop_lat` | Latitude géographique de l'arrêt. | 2026-08-27T16:17:33+02:00 |
| `stop_lon` | nombre décimal | Degrés, intervalle [-180, 180] | `public.stops.stop_lon` | Longitude géographique de l'arrêt. | 2026-08-27T16:17:33+02:00 |
