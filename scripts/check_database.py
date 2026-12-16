import os
import sys
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv
from mysql.connector import Error

PROJECT_ROOT = Path(__file__).resolve().parents[1]

EXPECTED_TABLES = {
    "datasets",
    "posts",
    "sentiment_results",
}


def main() -> int:
    load_dotenv(PROJECT_ROOT / ".env")

    connection = None
    cursor = None

    try:
        connection = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "127.0.0.1"),
            port=int(os.getenv("MYSQL_PORT", "3307")),
            database=os.environ["MYSQL_DATABASE"],
            user=os.environ["MYSQL_USER"],
            password=os.environ["MYSQL_PASSWORD"],
            charset="utf8mb4",
            connection_timeout=10,
        )

        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                VERSION(),
                DATABASE(),
                CURRENT_USER(),
                @@character_set_server,
                @@collation_server,
                @@session.time_zone
            """
        )

        (
            version,
            database,
            user,
            charset,
            collation,
            time_zone,
        ) = cursor.fetchone()

        print("Database connectivity: OK")
        print(f"MySQL version: {version}")
        print(f"Database: {database}")
        print(f"Authenticated user: {user}")
        print(f"Character set: {charset}")
        print(f"Collation: {collation}")
        print(f"Time zone: {time_zone}")

        cursor.execute("SHOW TABLES")

        tables = {row[0] for row in cursor.fetchall()}

        missing_tables = EXPECTED_TABLES - tables

        if missing_tables:
            print(
                "Missing tables: " + ", ".join(sorted(missing_tables)),
                file=sys.stderr,
            )
            return 1

        print("\nSchema verification: OK")

        for table in sorted(EXPECTED_TABLES):
            print(f"  [OK] {table}")

        if charset != "utf8mb4":
            print(
                "Unexpected server character set.",
                file=sys.stderr,
            )
            return 1

        cursor.execute(
            "SELECT %s",
            ("Sentimeter supports Unicode 😍",),
        )

        unicode_result = cursor.fetchone()[0]

        if unicode_result != "Sentimeter supports Unicode 😍":
            print(
                "Unicode round-trip failed.",
                file=sys.stderr,
            )
            return 1

        print("\nUnicode verification: OK")
        print("\nAll database infrastructure checks passed.")

        return 0

    except (Error, KeyError, ValueError) as exc:
        print(
            f"Database verification failed: {exc}",
            file=sys.stderr,
        )
        return 1

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


if __name__ == "__main__":
    raise SystemExit(main())
