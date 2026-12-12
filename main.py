import argparse


def print_results(rows):
    for i, row in enumerate(rows, 1):
        overview = (row.get("overview") or "")[:160]
        print(f"{i:>2}. {row['title']}  (distance {row['distance']:.4f})")
        print(f"    {row.get('genres') or ''}")
        print(f"    {overview}\n")


def main():
    parser = argparse.ArgumentParser(description="Movie Data Pipeline CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    subparsers.add_parser("migrate", help="Migrate data from LanceDB to PostgreSQL")

    init_parser = subparsers.add_parser("init-db", help="Initialize PostgreSQL schema")
    init_parser.add_argument("--drop", action="store_true", help="Drop existing table before creating")

    search_parser = subparsers.add_parser("search", help="Find movies matching a description")
    search_parser.add_argument("query", help='e.g. "a heist that goes wrong in space"')
    search_parser.add_argument("-k", type=int, default=10, help="number of results")

    similar_parser = subparsers.add_parser("similar", help="Find movies similar to a title")
    similar_parser.add_argument("title", help='e.g. "Iron Man"')
    similar_parser.add_argument("-k", type=int, default=5, help="number of results")

    args = parser.parse_args()

    # Imports are local so each command only needs the dependencies it uses.
    if args.command == "migrate":
        from src.migration import migrate_lancedb_to_postgres
        migrate_lancedb_to_postgres()
    elif args.command == "init-db":
        from src.database import init_db
        init_db(drop_existing=args.drop)
        print("Database initialized.")
    elif args.command == "search":
        from src.search import search_movies
        print_results(search_movies(args.query, k=args.k))
    elif args.command == "similar":
        from src.search import similar_movies
        matched, rows = similar_movies(args.title, k=args.k)
        print(f"Movies similar to: {matched or args.title}\n")
        print_results(rows)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
