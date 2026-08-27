"""Target dataset extraction and export functions."""

from contextlib import closing
from datetime import datetime
from pathlib import Path

import pandas as pd

from src.connexion import get_connection


COLUMN_METADATA = {
    "route_id": {
        "type": "texte",
        "unit_or_domain": "Identifiant GTFS de ligne",
        "source": "public.routes.route_id",
        "description": "Identifiant de la ligne de transport.",
    },
    "route_short_name": {
        "type": "texte",
        "unit_or_domain": "Nom court de ligne",
        "source": "public.routes.route_short_name",
        "description": (
            "Nom court de la ligne utilisé pour identifier "
            "le service auprès des voyageurs."
        ),
    },
    "stop_id": {
        "type": "texte",
        "unit_or_domain": "Identifiant GTFS d'arrêt",
        "source": "public.stops.stop_id",
        "description": "Identifiant de l'arrêt ou du point d'arrêt.",
    },
    "stop_name": {
        "type": "texte",
        "unit_or_domain": "Nom d'arrêt",
        "source": "public.stops.stop_name",
        "description": "Nom de l'arrêt affiché aux voyageurs.",
    },
    "stop_lat": {
        "type": "nombre décimal",
        "unit_or_domain": "Degrés, intervalle [-90, 90]",
        "source": "public.stops.stop_lat",
        "description": "Latitude géographique de l'arrêt.",
    },
    "stop_lon": {
        "type": "nombre décimal",
        "unit_or_domain": "Degrés, intervalle [-180, 180]",
        "source": "public.stops.stop_lon",
        "description": "Longitude géographique de l'arrêt.",
    },
}


def get_tram_stops():
    """Extract tram stops with route and geographic information.

    Returns:
        tuple: Column names and extracted dataset rows.
    """
    query = """
        SELECT DISTINCT
            route.route_id,
            route.route_short_name,
            stop.stop_id,
            stop.stop_name,
            stop.stop_lat,
            stop.stop_lon
        FROM public.routes AS route
        JOIN public.trips AS trip
            ON trip.route_id = route.route_id
        JOIN public.stop_times AS stop_time
            ON stop_time.trip_id = trip.trip_id
        JOIN public.stops AS stop
            ON stop.stop_id = stop_time.stop_id
        WHERE route.route_type = 0
        ORDER BY
            route.route_short_name,
            stop.stop_name;
    """

    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)

            column_names = [description[0] for description in cursor.description]

            rows = cursor.fetchall()

    return column_names, rows


def export_tram_stops():
    """Export the tram stop dataset to CSV and Parquet.

    Returns:
        dict: Export paths, extraction date, columns and row count.
    """
    columns, rows = get_tram_stops()

    dataframe = pd.DataFrame(
        rows,
        columns=columns,
    )

    output_dir = Path("data")
    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    csv_path = output_dir / "tram_stops.csv"
    parquet_path = output_dir / "tram_stops.parquet"

    extraction_date = datetime.now().astimezone().isoformat(timespec="seconds")

    dataframe.to_csv(
        csv_path,
        index=False,
        encoding="utf-8",
    )

    dataframe.to_parquet(
        parquet_path,
        index=False,
        engine="pyarrow",
        compression="snappy",
    )

    return {
        "csv_path": csv_path,
        "parquet_path": parquet_path,
        "extraction_date": extraction_date,
        "columns": columns,
        "row_count": len(dataframe),
    }


def generate_data_dictionary(columns, extraction_date):
    """Generate the data dictionary as a Markdown document.

    Args:
        columns: Names of the exported dataset columns.
        extraction_date: Date and time when the dataset was extracted.

    Returns:
        Path: Path of the generated data dictionary.
    """
    output_path = Path("docs/dictionnaire_donnees.md")

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with output_path.open(
        "w",
        encoding="utf-8",
    ) as file:
        file.write("# Dictionnaire de données\n\n")

        file.write("## Jeu de données\n\n")

        file.write(
            "**Nom :** Arrêts des lignes GTFS de type tram "
            "avec leur ligne et leurs coordonnées.\n\n"
        )

        file.write(f"**Date d'extraction :** " f"{extraction_date}\n\n")

        file.write("**Source :** base PostgreSQL contenant " "les données GTFS.\n\n")

        file.write(
            "**Données personnelles :** aucune donnée "
            "personnelle n'est présente dans cet extrait.\n\n"
        )

        file.write("## Colonnes\n\n")

        file.write(
            "| Colonne | Type | Unité ou domaine | "
            "Source | Description | Fraîcheur |\n"
        )

        file.write("|---|---|---|---|---|---|\n")

        for column_name in columns:
            metadata = COLUMN_METADATA.get(
                column_name,
                {},
            )

            data_type = metadata.get(
                "type",
                "Non documenté",
            )

            unit_or_domain = metadata.get(
                "unit_or_domain",
                "Non documenté",
            )

            source = metadata.get(
                "source",
                "Non documentée",
            )

            description = metadata.get(
                "description",
                "Non documentée",
            )

            file.write(
                f"| `{column_name}` "
                f"| {data_type} "
                f"| {unit_or_domain} "
                f"| `{source}` "
                f"| {description} "
                f"| {extraction_date} |\n"
            )

    return output_path
