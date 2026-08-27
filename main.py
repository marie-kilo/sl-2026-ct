"""Application entry point for dataset generation."""

from src.cartographie import generate_cartography_markdown
from src.extraction import (
    export_tram_stops,
    generate_data_dictionary,
)


def main():
    """Generate all project deliverables."""
    cartography_path = generate_cartography_markdown()

    export_result = export_tram_stops()

    dictionary_path = generate_data_dictionary(
        export_result["columns"],
        export_result["extraction_date"],
    )

    print("\n=== GÉNÉRATION DES LIVRABLES ===")

    print(f"- Cartographie : " f"{cartography_path}")

    print(f"- CSV : " f"{export_result['csv_path']}")

    print(f"- Parquet : " f"{export_result['parquet_path']}")

    print(f"- Dictionnaire : " f"{dictionary_path}")

    print(f"- Nombre de lignes extraites : " f"{export_result['row_count']}")

    print(f"- Date d'extraction : " f"{export_result['extraction_date']}")


if __name__ == "__main__":
    main()
