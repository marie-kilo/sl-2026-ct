"""PostgreSQL database connection management."""

import os

import psycopg2
from dotenv import load_dotenv


def get_connection():
    """Create and return a PostgreSQL database connection.

    Returns:
        psycopg2.extensions.connection: An active PostgreSQL connection.

    Raises:
        ValueError: If DATABASE_URL is not defined.
        psycopg2.Error: If the connection to PostgreSQL fails.
    """
    load_dotenv()

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL environment variable is not set.")

    return psycopg2.connect(database_url)
