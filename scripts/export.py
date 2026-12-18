import argparse
import csv
import json
import logging
import re
from datetime import UTC, datetime
from pathlib import Path

from sentimeter import (
    SentimentAnalyzer,
    SentimeterError,
    __version__,
    build_config_hash,
)
from sentimeter.integrations.mysql import (
    MySQLConfig,
    MySQLRepository,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]

LOGGER = logging.getLogger("sentimeter.export")


def load_queries(path: Path) -> dict[str, str]:

    content = path.read_text(encoding="utf-8")

    queries: dict[str, str] = {}
    current_name: str | None = None
    lines: list[str] = []

    for line in content.splitlines():
        if line.startswith("-- report:"):
            if current_name is not None:
                queries[current_name] = "\n".join(lines).strip()

            current_name = line.removeprefix("-- report:").strip()

            if not re.fullmatch(
                r"[a-z][a-z0-9_]*",
                current_name,
            ):
                raise ValueError(f"Invalid report name: {current_name}")

            if current_name in queries:
                raise ValueError(f"Duplicate report name: {current_name}")

            lines = []

        elif current_name is not None:
            lines.append(line)

    if current_name is not None:
        queries[current_name] = "\n".join(lines).strip()

    if not queries or any(not query for query in queries.values()):
        raise ValueError("Analytics file contains missing or empty queries.")

    return queries


def main() -> int:
    parser = argparse.ArgumentParser(description="Export SQL sentiment analytics.")

    parser.add_argument(
        "--env-file",
        type=Path,
        default=PROJECT_ROOT / ".env",
    )

    parser.add_argument(
        "--sql-file",
        type=Path,
        default=PROJECT_ROOT / "sql" / "analytics.sql",
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=PROJECT_ROOT / "reports" / "analytics",
    )

    parser.add_argument(
        "--library-version",
        default=__version__,
    )

    parser.add_argument(
        "--config-hash",
        default=None,
        help="Use an existing analysis configuration hash.",
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    try:
        queries = load_queries(args.sql_file)

        analyzer = SentimentAnalyzer()

        config_hash = (
            args.config_hash
            if args.config_hash is not None
            else build_config_hash(analyzer)
        )

        if not re.fullmatch(r"[0-9a-f]{64}", config_hash):
            raise ValueError("Invalid configuration hash.")

        repository = MySQLRepository(MySQLConfig.from_env(args.env_file))

        timestamp = datetime.now(UTC)

        output_dir = args.output_dir / timestamp.strftime("%Y%m%dT%H%M%S%fZ")

        output_dir.mkdir(
            parents=True,
            exist_ok=False,
        )

        parameters = (
            analyzer.engine.name,
            args.library_version,
            config_hash,
        )

        manifest = {
            "created_at": timestamp.isoformat(),
            "engine": analyzer.engine.name,
            "library_version": args.library_version,
            "config_hash": config_hash,
            "reports": {},
        }

        with repository.transaction() as cursor:
            for name, query in queries.items():
                cursor.execute(query, parameters)

                rows = cursor.fetchall()
                fieldnames = list(cursor.column_names)

                output_path = output_dir / f"{name}.csv"

                with output_path.open(
                    "w",
                    encoding="utf-8-sig",
                    newline="",
                ) as file:
                    writer = csv.DictWriter(
                        file,
                        fieldnames=fieldnames,
                    )

                    writer.writeheader()
                    writer.writerows(rows)

                manifest["reports"][name] = {
                    "filename": output_path.name,
                    "rows": len(rows),
                }

                LOGGER.info(
                    "Exported %s: %d rows",
                    name,
                    len(rows),
                )

        manifest_path = output_dir / "manifest.json"

        manifest_path.write_text(
            json.dumps(manifest, indent=2),
            encoding="utf-8",
        )

        print(f"\nReports saved to: {output_dir}")

        return 0

    except (
        SentimeterError,
        OSError,
        ValueError,
    ):
        LOGGER.exception("Analytics export failed")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
