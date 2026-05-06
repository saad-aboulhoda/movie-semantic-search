import argparse
import sys
from src.migration import migrate_lancedb_to_postgres
from src.database import init_db

def main():
    parser = argparse.ArgumentParser(description="Movie Data Pipeline CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Migrate command
    migrate_parser = subparsers.add_parser("migrate", help="Migrate data from LanceDB to PostgreSQL")
    
    # Init-db command
    init_parser = subparsers.add_parser("init-db", help="Initialize PostgreSQL schema")
    init_parser.add_argument("--drop", action="store_true", help="Drop existing table before creating")

    args = parser.parse_args()

    if args.command == "migrate":
        migrate_lancedb_to_postgres()
    elif args.command == "init-db":
        init_db(drop_existing=args.drop)
        print("Database initialized.")
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
