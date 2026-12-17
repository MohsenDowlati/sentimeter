import argparse
import hashlib
import json
import logging
from datetime import UTC, datetime
from pathlib import Path

from sentimeter import SentimeterError, __version__
from sentimeter.datasets import (
    DatasetIngestor,
    available_datasets,
    create_adapter,
)
from sentimeter.integrations.mysql import (
    MySQLConfig,
    MySQLRepository,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]

LOGGER = logging.getLogger("sentimeter.ingest")


def hash_file(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(
            file,
            "sha256",
        ).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(
        description=("Import public sentiment datasets into MySQL.")
    )

    parser.add_argument(
        "--dataset",
        choices=("all", *available_datasets()),
        default="all",
    )

    parser.add_argument(
        "--data-root",
        type=Path,
        default=PROJECT_ROOT / "data" / "raw",
    )

    parser.add_argument(
        "--batch-size",
        type=int,
        default=1000,
    )

    parser.add_argument(
        "--env-file",
        type=Path,
        default=PROJECT_ROOT / ".env",
    )

    parser.add_argument(
        "--report-dir",
        type=Path,
        default=(PROJECT_ROOT / "reports" / "ingestion"),
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format=("%(asctime)s %(levelname)s %(message)s"),
    )

    names = available_datasets() if args.dataset == "all" else (args.dataset,)

    directories = {
        "twitter-entity": "twitter_entity",
        "twitter-airline": "twitter_airline",
        "uci-reviews": "uci_reviews",
    }

    try:
        adapters = [create_adapter(name, args.data_root) for name in names]

        for adapter in adapters:
            adapter.validate_files()

        config = MySQLConfig.from_env(args.env_file)

        repository = MySQLRepository(config)

        if not repository.ping():
            LOGGER.error("Database health check failed.")
            return 1

        ingestor = DatasetIngestor(
            repository,
            batch_size=args.batch_size,
        )

        args.report_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        reports = []

        for adapter in adapters:
            name = adapter.metadata.name

            LOGGER.info(
                "Importing dataset: %s",
                name,
            )

            directory = args.data_root / directories[name]

            source_files = {
                filename: hash_file(directory / filename)
                for filename in adapter.required_files
            }

            stats = ingestor.ingest(adapter)

            report = stats.to_dict()

            report["source_sha256"] = source_files

            reports.append(report)

            LOGGER.info(
                "%s: read=%s valid=%s invalid=%s inserted=%s duplicates=%s",
                name,
                stats.rows_read,
                stats.valid_rows,
                stats.invalid_rows,
                stats.inserted_rows,
                stats.duplicate_rows,
            )

        timestamp = datetime.now(UTC)

        summary = {
            "created_at": timestamp.isoformat(),
            "library_version": __version__,
            "batch_size": args.batch_size,
            "datasets": reports,
            "totals": {
                field: sum(report[field] for report in reports)
                for field in (
                    "expected_rows",
                    "rows_read",
                    "valid_rows",
                    "invalid_rows",
                    "unlabeled_rows",
                    "inserted_rows",
                    "duplicate_rows",
                )
            },
        }

        filename = "ingestion-" + timestamp.strftime("%Y%m%dT%H%M%S%fZ") + ".json"

        report_path = args.report_dir / filename

        report_path.write_text(
            json.dumps(
                summary,
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        print("\nIngestion completed")
        print("=" * 60)

        for field, value in summary["totals"].items():
            print(f"{field}: {value:,}")

        print(f"\nReport: {report_path}")

        return 0

    except (
        SentimeterError,
        OSError,
        ValueError,
        RuntimeError,
    ):
        LOGGER.exception("Ingestion failed")

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
