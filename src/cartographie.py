"""Database cartography functions."""

from contextlib import closing
from pathlib import Path

from psycopg2 import sql

from src.connexion import get_connection


# 1. Structure de la base


def get_tables():
    """Retrieve all tables from the public schema.

    Returns:
        list[tuple]: Schema and table names.
    """
    query = """
        SELECT
            table_schema,
            table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
            AND table_type = 'BASE TABLE'
        ORDER BY table_name;
    """

    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()


def get_columns():
    """Retrieve columns and their data types from the public schema.

    Returns:
        list[tuple]: Table, column, data type and nullability information.
    """
    query = """
        SELECT
            table_name,
            column_name,
            data_type,
            is_nullable
        FROM information_schema.columns
        WHERE table_schema = 'public'
        ORDER BY
            table_name,
            ordinal_position;
    """

    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()


def get_table_volumes():
    """Count the number of rows in each public table.

    Returns:
        list[tuple]: Table names and corresponding row counts.
    """
    tables = get_tables()
    volumes = []

    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            for _, table_name in tables:
                query = f"""
                    SELECT COUNT(*)
                    FROM public."{table_name}";
                """

                cursor.execute(query)
                row_count = cursor.fetchone()[0]

                volumes.append((table_name, row_count))

    return volumes


def display_tables():
    """Display all tables from the public schema."""
    tables = get_tables()

    print("\n=== TABLES DE LA BASE ===")

    for schema, table_name in tables:
        print(f"- {schema}.{table_name}")


def display_columns():
    """Display columns and data types for all public tables."""
    columns = get_columns()

    print("\n=== COLONNES ET TYPES ===")

    current_table = None

    for table_name, column_name, data_type, is_nullable in columns:
        if table_name != current_table:
            print(f"\nTable : public.{table_name}")
            current_table = table_name

        print(f"  - {column_name}: " f"{data_type} " f"(nullable: {is_nullable})")


# 2. Qualité : NULL


def get_null_counts():
    """Count NULL values in nullable columns.

    Returns:
        list[tuple]: Table, column and number of NULL values.
    """
    columns = get_columns()
    null_counts = []

    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            for (
                table_name,
                column_name,
                _,
                is_nullable,
            ) in columns:
                if is_nullable != "YES":
                    continue

                query = f"""
                    SELECT COUNT(*)
                    FROM public."{table_name}"
                    WHERE "{column_name}" IS NULL;
                """

                cursor.execute(query)
                null_count = cursor.fetchone()[0]

                if null_count > 0:
                    null_counts.append((table_name, column_name, null_count))

    return null_counts


def get_parent_station_quality():
    """Analyze parent station values according to location type.

    Returns:
        list[tuple]: Location type, parent station status and row count.
    """
    query = """
        SELECT
            location_type,
            CASE
                WHEN parent_station IS NULL THEN 'NULL'
                ELSE 'RENSEIGNE'
            END AS parent_station_status,
            COUNT(*) AS stop_count
        FROM public.stops
        GROUP BY
            location_type,
            parent_station_status
        ORDER BY
            location_type,
            parent_station_status;
    """

    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()


# 3. Qualité : doublons


def get_duplicate_values(table_name, column_name):
    """Find duplicated non-NULL values in a specified column.

    Args:
        table_name: Name of the table to check.
        column_name: Name of the column to check.

    Returns:
        list[tuple]: Duplicated values and their occurrence counts.
    """
    query = sql.SQL(
        """
        SELECT
            {column},
            COUNT(*) AS occurrence_count
        FROM {table}
        WHERE {column} IS NOT NULL
        GROUP BY {column}
        HAVING COUNT(*) > 1
        ORDER BY occurrence_count DESC;
        """
    ).format(
        column=sql.Identifier(column_name),
        table=sql.Identifier("public", table_name),
    )

    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()


def get_duplicate_combinations(table_name, column_names):
    """Find duplicated combinations of values in specified columns.

    Args:
        table_name: Name of the table to check.
        column_names: Names of the columns forming the combination.

    Returns:
        list[tuple]: Duplicated combinations and their occurrence counts.
    """
    columns = [sql.Identifier(column_name) for column_name in column_names]

    columns_sql = sql.SQL(", ").join(columns)

    query = sql.SQL(
        """
        SELECT
            {columns},
            COUNT(*) AS occurrence_count
        FROM {table}
        GROUP BY {columns}
        HAVING COUNT(*) > 1
        ORDER BY occurrence_count DESC;
        """
    ).format(
        columns=columns_sql,
        table=sql.Identifier("public", table_name),
    )

    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()


# 4. Qualité : valeurs aberrantes


def get_coordinate_outliers():
    """Count stop coordinates outside valid geographic ranges.

    Returns:
        tuple: Counts of invalid latitude and longitude values.
    """
    query = """
        SELECT
            COUNT(*) FILTER (
                WHERE stop_lat < -90
                    OR stop_lat > 90
            ) AS invalid_latitude,
            COUNT(*) FILTER (
                WHERE stop_lon < -180
                    OR stop_lon > 180
            ) AS invalid_longitude
        FROM public.stops;
    """

    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchone()


def get_route_type_distribution():
    """Retrieve route types and their occurrence counts.

    Returns:
        list[tuple]: Route type values and their occurrence counts.
    """
    query = """
        SELECT
            route_type,
            COUNT(*) AS occurrence_count
        FROM public.routes
        GROUP BY route_type
        ORDER BY route_type;
    """

    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()


def get_location_type_distribution():
    """Retrieve stop location types and their occurrence counts.

    Returns:
        list[tuple]: Location type values and occurrence counts.
    """
    query = """
        SELECT
            location_type,
            COUNT(*) AS occurrence_count
        FROM public.stops
        GROUP BY location_type
        ORDER BY location_type;
    """

    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()


def get_transfer_type_distribution():
    """Retrieve transfer types and their occurrence counts.

    Returns:
        list[tuple]: Transfer type values and occurrence counts.
    """
    query = """
        SELECT
            transfer_type,
            COUNT(*) AS occurrence_count
        FROM public.transfers
        GROUP BY transfer_type
        ORDER BY transfer_type;
    """

    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()


def get_transfer_time_quality():
    """Analyze minimum transfer time values.

    Returns:
        tuple: NULL count, negative count, minimum and maximum times.
    """
    query = """
        SELECT
            COUNT(*) FILTER (
                WHERE min_transfer_time IS NULL
            ) AS null_count,
            COUNT(*) FILTER (
                WHERE min_transfer_time < 0
            ) AS negative_count,
            MIN(min_transfer_time) AS minimum_time,
            MAX(min_transfer_time) AS maximum_time
        FROM public.transfers
        WHERE transfer_type = 2;
    """

    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchone()


def get_calendar_date_quality():
    """Check calendar start and end date consistency.

    Returns:
        tuple: Invalid period count and minimum and maximum dates.
    """
    query = """
        SELECT
            COUNT(*) FILTER (
                WHERE start_date > end_date
            ) AS invalid_period_count,
            MIN(start_date) AS earliest_start_date,
            MAX(end_date) AS latest_end_date
        FROM public.calendar;
    """

    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchone()


def get_extended_gtfs_times():
    """Analyze GTFS times with hour values greater than or equal to 24.

    Returns:
        tuple: Counts of extended arrival and departure times and
        maximum observed hour values.
    """
    query = """
        SELECT
            COUNT(*) FILTER (
                WHERE SPLIT_PART(arrival_time, ':', 1)::integer >= 24
            ) AS extended_arrival_count,
            COUNT(*) FILTER (
                WHERE SPLIT_PART(departure_time, ':', 1)::integer >= 24
            ) AS extended_departure_count,
            MAX(
                SPLIT_PART(arrival_time, ':', 1)::integer
            ) AS max_arrival_hour,
            MAX(
                SPLIT_PART(departure_time, ':', 1)::integer
            ) AS max_departure_hour
        FROM public.stop_times;
    """

    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchone()


def get_gtfs_time_component_quality():
    """Check minute and second components of GTFS time values.

    Returns:
        tuple: Counts of invalid arrival and departure time components.
    """
    query = """
        SELECT
            COUNT(*) FILTER (
                WHERE SPLIT_PART(arrival_time, ':', 2)::integer < 0
                    OR SPLIT_PART(arrival_time, ':', 2)::integer >= 60
                    OR SPLIT_PART(arrival_time, ':', 3)::integer < 0
                    OR SPLIT_PART(arrival_time, ':', 3)::integer >= 60
            ) AS invalid_arrival_count,
            COUNT(*) FILTER (
                WHERE SPLIT_PART(departure_time, ':', 2)::integer < 0
                    OR SPLIT_PART(departure_time, ':', 2)::integer >= 60
                    OR SPLIT_PART(departure_time, ':', 3)::integer < 0
                    OR SPLIT_PART(departure_time, ':', 3)::integer >= 60
            ) AS invalid_departure_count
        FROM public.stop_times;
    """

    with closing(get_connection()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchone()


# 5. Synthèse des constats de qualité


def get_quality_findings():
    """Build quality findings for the database cartography.

    Returns:
        dict: Quality findings grouped by table name.
    """
    findings = {
        "agency": [],
        "calendar": [],
        "calendar_dates": [],
        "routes": [],
        "stop_times": [],
        "stops": [],
        "transfers": [],
        "trips": [],
    }

    # NULL values
    null_counts = get_null_counts()

    for table_name, column_name, null_count in null_counts:
        findings[table_name].append(
            f"Valeurs NULL : colonne `{column_name}` : " f"{null_count} valeur(s) NULL."
        )

    # Geographic coordinates
    invalid_latitude, invalid_longitude = get_coordinate_outliers()

    findings["stops"].append(
        "Coordonnées géographiques : "
        f"{invalid_latitude} latitude(s) hors [-90, 90] et "
        f"{invalid_longitude} longitude(s) hors [-180, 180]."
    )

    # Stop and station types
    location_types = get_location_type_distribution()

    formatted_location_types = ", ".join(
        f"type {location_type} : {count}" for location_type, count in location_types
    )

    findings["stops"].append(
        "Types de lieux observés : " f"{formatted_location_types}."
    )

    # parent_station particularity
    parent_station_quality = get_parent_station_quality()

    for (
        location_type,
        parent_station_status,
        count,
    ) in parent_station_quality:
        if location_type == 1 and parent_station_status == "NULL":
            findings["stops"].append(
                f"Les {count} station(s) avec "
                "`location_type=1` ont "
                "`parent_station` à NULL. "
                "Cette situation est cohérente avec la "
                "structure GTFS : une station principale "
                "n'a pas besoin de station parente."
            )

    # Route types
    route_types = get_route_type_distribution()

    formatted_route_types = ", ".join(
        f"type {route_type} : {count}" for route_type, count in route_types
    )

    findings["routes"].append("Types de lignes observés : " f"{formatted_route_types}.")

    # Calendar dates
    (
        invalid_period_count,
        earliest_start_date,
        latest_end_date,
    ) = get_calendar_date_quality()

    findings["calendar"].append(
        f"{invalid_period_count} période(s) avec "
        "`start_date` > `end_date`. "
        f"Période couverte : {earliest_start_date} "
        f"à {latest_end_date}."
    )

    # Transfer types
    transfer_types = get_transfer_type_distribution()

    formatted_transfer_types = ", ".join(
        f"type {transfer_type} : {count}" for transfer_type, count in transfer_types
    )

    findings["transfers"].append(
        "Types de correspondance observés : " f"{formatted_transfer_types}."
    )

    # Transfer time quality
    (
        null_count,
        negative_count,
        minimum_time,
        maximum_time,
    ) = get_transfer_time_quality()

    findings["transfers"].append(
        "`min_transfer_time` : "
        f"{null_count} valeur(s) NULL, "
        f"{negative_count} valeur(s) négative(s), "
        f"minimum {minimum_time} s, "
        f"maximum {maximum_time} s."
    )

    # Extended GTFS times
    (
        extended_arrival_count,
        extended_departure_count,
        max_arrival_hour,
        max_departure_hour,
    ) = get_extended_gtfs_times()

    findings["stop_times"].append(
        "Particularité GTFS : "
        f"{extended_arrival_count} horaire(s) d'arrivée et "
        f"{extended_departure_count} horaire(s) de départ "
        "ont une heure supérieure ou égale à 24. "
        "Les heures maximales observées sont "
        f"{max_arrival_hour} pour les arrivées et "
        f"{max_departure_hour} pour les départs. "
        "Ces valeurs sont autorisées par le format GTFS."
    )

    # GTFS time quality
    (
        invalid_arrival_count,
        invalid_departure_count,
    ) = get_gtfs_time_component_quality()

    findings["stop_times"].append(
        "Composantes horaires invalides : "
        f"{invalid_arrival_count} arrivée(s) et "
        f"{invalid_departure_count} départ(s)."
    )

    # Duplicate values on logical identifiers
    simple_keys = [
        ("agency", "agency_id"),
        ("calendar", "service_id"),
        ("routes", "route_id"),
        ("stops", "stop_id"),
        ("trips", "trip_id"),
    ]

    for table_name, column_name in simple_keys:
        duplicates = get_duplicate_values(
            table_name,
            column_name,
        )

        if duplicates:
            findings[table_name].append(
                f"Doublons détectés sur `{column_name}` : "
                f"{len(duplicates)} valeur(s) dupliquée(s)."
            )
        else:
            findings[table_name].append(
                f"Aucun doublon détecté sur " f"`{column_name}`."
            )

    # Duplicate combinations on logical keys
    composite_keys = [
        (
            "calendar_dates",
            ["service_id", "date"],
        ),
        (
            "stop_times",
            ["trip_id", "stop_sequence"],
        ),
        (
            "transfers",
            [
                "from_stop_id",
                "to_stop_id",
                "transfer_type",
                "min_transfer_time",
            ],
        ),
    ]

    for table_name, column_names in composite_keys:
        duplicates = get_duplicate_combinations(
            table_name,
            column_names,
        )

        formatted_columns = ", ".join(
            f"`{column_name}`" for column_name in column_names
        )

        if duplicates:
            findings[table_name].append(
                "Doublons détectés sur la combinaison "
                f"{formatted_columns} : "
                f"{len(duplicates)} combinaison(s) "
                "dupliquée(s)."
            )
        else:
            findings[table_name].append(
                "Aucun doublon détecté sur la combinaison " f"{formatted_columns}."
            )

    return findings


# 6. Métadonnées métier des tables

TABLE_METADATA = {
    "agency": {
        "role": (
            "Décrit les agences de transport dont les services "
            "sont présents dans le jeu de données."
        ),
        "key_columns": [
            "agency_id",
            "agency_name",
        ],
    },
    "calendar": {
        "role": (
            "Définit les jours habituels de circulation des services "
            "sur une période donnée."
        ),
        "key_columns": [
            "service_id",
            "start_date",
            "end_date",
        ],
    },
    "calendar_dates": {
        "role": (
            "Définit les exceptions au calendrier habituel, "
            "comme l'ajout ou la suppression d'un service "
            "à une date précise."
        ),
        "key_columns": [
            "service_id",
            "date",
            "exception_type",
        ],
    },
    "routes": {
        "role": (
            "Décrit les lignes de transport et le mode de transport "
            "associé à chaque ligne."
        ),
        "key_columns": [
            "route_id",
            "agency_id",
            "route_short_name",
            "route_type",
        ],
    },
    "stop_times": {
        "role": (
            "Décrit les horaires d'arrivée et de départ aux arrêts "
            "pour chaque trajet."
        ),
        "key_columns": [
            "trip_id",
            "stop_id",
            "stop_sequence",
            "arrival_time",
            "departure_time",
        ],
    },
    "stops": {
        "role": (
            "Décrit les arrêts et stations du réseau ainsi que "
            "leurs coordonnées géographiques."
        ),
        "key_columns": [
            "stop_id",
            "stop_name",
            "stop_lat",
            "stop_lon",
            "location_type",
            "parent_station",
        ],
    },
    "transfers": {
        "role": (
            "Décrit les règles de correspondance entre les arrêts "
            "et le temps minimal nécessaire pour certaines correspondances."
        ),
        "key_columns": [
            "from_stop_id",
            "to_stop_id",
            "transfer_type",
            "min_transfer_time",
        ],
    },
    "trips": {
        "role": (
            "Décrit les trajets réalisés sur les différentes lignes "
            "et les services auxquels ils appartiennent."
        ),
        "key_columns": [
            "trip_id",
            "route_id",
            "service_id",
            "trip_headsign",
            "direction_id",
        ],
    },
}

# 7. Génération de la synthèse détaillée de qualité


def generate_quality_report_section(file):
    """Write the detailed quality report in the Markdown document.

    Args:
        file: Open Markdown file used to write the report.
    """
    file.write("# Synthèse détaillée de la qualité\n\n")

    # NULL values
    file.write("## Valeurs NULL\n\n")

    null_counts = get_null_counts()

    if null_counts:
        for table_name, column_name, null_count in null_counts:
            formatted_count = f"{null_count:,}".replace(",", " ")

            file.write(
                f"- `{table_name}.{column_name}` : "
                f"{formatted_count} valeur(s) NULL.\n"
            )
    else:
        file.write("- Aucune valeur NULL détectée.\n")

    file.write("\n")

    # parent_station particularity
    file.write("### Particularité de `stops.parent_station`\n\n")

    parent_station_quality = get_parent_station_quality()

    for (
        location_type,
        parent_station_status,
        count,
    ) in parent_station_quality:
        formatted_count = f"{count:,}".replace(",", " ")

        file.write(
            f"- `location_type={location_type}`, "
            f"`parent_station={parent_station_status}` : "
            f"{formatted_count} ligne(s).\n"
        )

    file.write(
        "\nLes valeurs NULL de `parent_station` pour les stations "
        "de `location_type=1` sont cohérentes avec la structure "
        "GTFS : une station principale n'a pas besoin de station "
        "parente.\n\n"
    )

    # Duplicates
    file.write("## Doublons\n\n")

    simple_keys = [
        ("agency", "agency_id"),
        ("calendar", "service_id"),
        ("routes", "route_id"),
        ("stops", "stop_id"),
        ("trips", "trip_id"),
    ]

    for table_name, column_name in simple_keys:
        duplicates = get_duplicate_values(
            table_name,
            column_name,
        )

        if duplicates:
            file.write(
                f"- `{table_name}.{column_name}` : "
                f"{len(duplicates)} valeur(s) dupliquée(s).\n"
            )
        else:
            file.write(f"- `{table_name}.{column_name}` : " "aucun doublon détecté.\n")

    composite_keys = [
        (
            "calendar_dates",
            ["service_id", "date"],
        ),
        (
            "stop_times",
            ["trip_id", "stop_sequence"],
        ),
        (
            "transfers",
            [
                "from_stop_id",
                "to_stop_id",
                "transfer_type",
                "min_transfer_time",
            ],
        ),
    ]

    for table_name, column_names in composite_keys:
        duplicates = get_duplicate_combinations(
            table_name,
            column_names,
        )

        formatted_columns = ", ".join(
            f"`{column_name}`" for column_name in column_names
        )

        if duplicates:
            file.write(
                f"- `{table_name}` sur {formatted_columns} : "
                f"{len(duplicates)} combinaison(s) "
                "dupliquée(s).\n"
            )
        else:
            file.write(
                f"- `{table_name}` sur {formatted_columns} : "
                "aucun doublon détecté.\n"
            )

    file.write("\n")

    # Geographic coordinates
    file.write("## Valeurs aberrantes et contrôles de domaine\n\n")

    file.write("### Coordonnées géographiques\n\n")

    invalid_latitude, invalid_longitude = get_coordinate_outliers()

    file.write(f"- Latitudes hors `[-90, 90]` : " f"{invalid_latitude}.\n")
    file.write(f"- Longitudes hors `[-180, 180]` : " f"{invalid_longitude}.\n\n")

    # Route types
    file.write("### Types de lignes\n\n")

    route_types = get_route_type_distribution()

    for route_type, count in route_types:
        file.write(f"- `route_type={route_type}` : " f"{count} ligne(s).\n")

    file.write(
        "\nLes valeurs observées correspondent aux modes présents "
        "dans ce jeu de données GTFS.\n\n"
    )

    # Location types
    file.write("### Types de lieux\n\n")

    location_types = get_location_type_distribution()

    for location_type, count in location_types:
        formatted_count = f"{count:,}".replace(",", " ")

        file.write(
            f"- `location_type={location_type}` : " f"{formatted_count} ligne(s).\n"
        )

    file.write("\n")

    # Transfer quality
    file.write("### Correspondances\n\n")

    transfer_types = get_transfer_type_distribution()

    for transfer_type, count in transfer_types:
        formatted_count = f"{count:,}".replace(",", " ")

        file.write(
            f"- `transfer_type={transfer_type}` : " f"{formatted_count} ligne(s).\n"
        )

    (
        transfer_null_count,
        negative_count,
        minimum_time,
        maximum_time,
    ) = get_transfer_time_quality()

    file.write(f"- `min_transfer_time` NULL : " f"{transfer_null_count}.\n")
    file.write(f"- `min_transfer_time` négatif : " f"{negative_count}.\n")
    formatted_minimum_time = f"{minimum_time:,}".replace(",", " ")

    formatted_maximum_time = f"{maximum_time:,}".replace(",", " ")

    file.write(f"- Temps minimal observé : " f"{formatted_minimum_time} secondes.\n")

    file.write(f"- Temps maximal observé : " f"{formatted_maximum_time} secondes.\n\n")

    # Calendar dates
    file.write("### Cohérence des périodes de service\n\n")

    (
        invalid_period_count,
        earliest_start_date,
        latest_end_date,
    ) = get_calendar_date_quality()

    file.write(
        f"- Périodes avec `start_date > end_date` : " f"{invalid_period_count}.\n"
    )
    file.write(f"- Date de début la plus ancienne : " f"{earliest_start_date}.\n")
    file.write(f"- Date de fin la plus éloignée : " f"{latest_end_date}.\n\n")

    # Extended GTFS times
    file.write("## Particularité des horaires GTFS\n\n")

    (
        extended_arrival_count,
        extended_departure_count,
        max_arrival_hour,
        max_departure_hour,
    ) = get_extended_gtfs_times()

    formatted_arrivals = f"{extended_arrival_count:,}".replace(",", " ")
    formatted_departures = f"{extended_departure_count:,}".replace(",", " ")

    file.write(f"- `arrival_time` avec heure >= 24 : " f"{formatted_arrivals}.\n")
    file.write(f"- `departure_time` avec heure >= 24 : " f"{formatted_departures}.\n")
    file.write(f"- Heure maximale d'arrivée : " f"{max_arrival_hour}.\n")
    file.write(f"- Heure maximale de départ : " f"{max_departure_hour}.\n\n")

    file.write(
        "**Interprétation :** ces horaires peuvent sembler "
        "aberrants, mais ils sont normaux en GTFS. Une heure "
        "supérieure ou égale à 24 permet de représenter un service "
        "qui continue après minuit tout en restant rattaché au "
        "même jour de service.\n\n"
    )

    # Time components
    file.write("### Validité des minutes et secondes\n\n")

    (
        invalid_arrival_count,
        invalid_departure_count,
    ) = get_gtfs_time_component_quality()

    file.write(
        f"- `arrival_time` avec minutes ou secondes invalides : "
        f"{invalid_arrival_count}.\n"
    )
    file.write(
        f"- `departure_time` avec minutes ou secondes invalides : "
        f"{invalid_departure_count}.\n\n"
    )


# 8. Génération du document de cartographie


def generate_cartography_markdown():
    """Generate a Markdown document describing the database."""
    tables = get_tables()
    columns = get_columns()
    volumes = get_table_volumes()
    quality_findings = get_quality_findings()

    volume_by_table = {table_name: row_count for table_name, row_count in volumes}

    output_path = Path("docs/cartographie.md")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        file.write("# Cartographie de la base GTFS\n\n")

        file.write(
            "Ce document est généré automatiquement à partir "
            "de la base PostgreSQL.\n\n"
        )

        for _, table_name in tables:
            file.write(f"## Table `{table_name}`\n\n")

            metadata = TABLE_METADATA.get(
                table_name,
                {},
            )

            role = metadata.get(
                "role",
                "Rôle non documenté.",
            )

            key_columns = metadata.get(
                "key_columns",
                [],
            )

            # Rôle
            file.write("### Rôle\n\n")
            file.write(f"{role}\n\n")

            # Colonnes clés
            file.write("### Colonnes clés\n\n")

            if key_columns:
                formatted_columns = ", ".join(f"`{column}`" for column in key_columns)

                file.write(f"{formatted_columns}\n\n")
            else:
                file.write("Aucune colonne clé documentée.\n\n")

            # Volumétrie
            row_count = volume_by_table[table_name]

            formatted_row_count = f"{row_count:,}".replace(",", " ")

            file.write("### Volumétrie\n\n")

            file.write(f"**{formatted_row_count} ligne(s)**\n\n")

            # Colonnes et types
            file.write("### Colonnes\n\n")

            file.write("| Colonne | Type PostgreSQL | " "NULL autorisé |\n")

            file.write("|---|---|---|\n")

            for (
                column_table,
                column_name,
                data_type,
                is_nullable,
            ) in columns:
                if column_table != table_name:
                    continue

                file.write(
                    f"| `{column_name}` " f"| `{data_type}` " f"| {is_nullable} |\n"
                )

            file.write("\n")

            # Qualité et particularités
            findings = quality_findings.get(
                table_name,
                [],
            )

            if findings:
                file.write("### Qualité et particularités\n\n")

                for finding in findings:
                    file.write(f"- {finding}\n")

                file.write("\n")

        # Synthèse détaillée des contrôles qualité
        generate_quality_report_section(file)

    return output_path
