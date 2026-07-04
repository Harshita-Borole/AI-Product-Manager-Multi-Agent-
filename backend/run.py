import argparse

from app.config import Config


def main():
    parser = argparse.ArgumentParser(description="AI Product Manager backend")
    parser.add_argument(
        "--no-db",
        action="store_true",
        help="Run with in-memory state only (no SQLite persistence/checkpointing).",
    )
    args = parser.parse_args()

    if args.no_db:
        Config.NO_DB = True

    from app import create_app

    app = create_app()
    app.run(port=Config.FLASK_PORT, debug=True, use_reloader=False)


if __name__ == "__main__":
    main()
