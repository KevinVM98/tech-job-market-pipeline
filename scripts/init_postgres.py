from ingestion.loaders.postgres import check_connection, get_connection, init_schema


def main() -> None:
    with get_connection() as connection:
        version = check_connection(connection)
        init_schema(connection)

    print("Postgres connection successful.")
    print(version)
    print("Schema and tables initialized.")


if __name__ == "__main__":
    main()