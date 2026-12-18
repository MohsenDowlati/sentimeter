import argparse
import json
import logging
from datetime import UTC, datetime
from pathlib import Path

from sentimeter import (
    SentimentAnalyzer,
    SentimentThresholds,
    SentimeterError,
)
from sentimeter.datasets import available_datasets
from sentimeter.integrations.mysql import (
    MySQLConfig,
    MySQLRepository,
)
from sentimeter.processing import BatchAnalyzer

PROJECT_ROOT = Path(__file__).resolve().parents[1]

LOGGER = logging.getLogger("sentimeter.analyze")


def get_dataset_id(
    repository: MySQLRepository,
    name: str,
) -> int:

    with repository.transaction() as cursor:
        cursor.execute(
            "SELECT id FROM datasets WHERE name = %s",
            (name,),
        )
        row = cursor.fetchone()

    if row is None:
        raise ValueError(f"Dataset {name!r} has not been imported.")

    return int(row["id"])


def main() -> int:
    parser = argparse.ArgumentParser(description="Run batch sentiment analysis.")

    parser.add_argument(
        "--dataset",
        choices=("all", *available_datasets()),
        default="all",
    )

    parser.add_argument(
        "--batch-size",
        type=int,
        default=1000,
    )

    parser.add_argument(
        "--negative-threshold",
        type=float,
        default=-0.05,
    )

    parser.add_argument(
        "--positive-threshold",
        type=float,
        default=0.05,
    )

    parser.add_argument(
        "--env-file",
        type=Path,
        default=PROJECT_ROOT / ".env",
    )

    parser.add_argument(
        "--report-dir",
        type=Path,
        default=PROJECT_ROOT / "reports" / "analysis",
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    names = available_datasets() if args.dataset == "all" else (args.dataset,)

    try:
        repository = MySQLRepository(MySQLConfig.from_env(args.env_file))

        if not repository.ping():
            raise RuntimeError("Database health check failed.")

        analyzer = SentimentAnalyzer(
            thresholds=SentimentThresholds(
                negative=args.negative_threshold,
                positive=args.positive_threshold,
            )
        )

        processor = BatchAnalyzer(
            repository,
            analyzer,
            batch_size=args.batch_size,
        )

        datasets = {name: get_dataset_id(repository, name) for name in names}

        args.report_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        for name, dataset_id in datasets.items():
            LOGGER.info(
                "Analyzing dataset: %s",
                name,
            )

            stats = processor.run(dataset_id)

            report = stats.to_dict()
            report["dataset"] = name
            report["total_posts"] = repository.count_posts(dataset_id)

            report["thresholds"] = {
                "negative": args.negative_threshold,
                "positive": args.positive_threshold,
            }

            timestamp = datetime.now(UTC)
            report["created_at"] = timestamp.isoformat()

            filename = f"{name}-" + timestamp.strftime("%Y%m%dT%H%M%S%fZ") + ".json"

            report_path = args.report_dir / filename

            report_path.write_text(
                json.dumps(
                    report,
                    indent=2,
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )

            LOGGER.info(
                "%s: processed=%d analyzed=%d skipped=%d "
                "inserted=%d duplicates=%d throughput=%.2f rows/s",
                name,
                stats.processed_rows,
                stats.analyzed_rows,
                stats.skipped_rows,
                stats.inserted_rows,
                stats.duplicate_rows,
                stats.rows_per_second,
            )

            print(f"Configuration hash: {stats.config_hash}")
            print(f"Report: {report_path}")

        return 0

    except (
        SentimeterError,
        OSError,
        ValueError,
        RuntimeError,
    ):
        LOGGER.exception("Batch analysis failed")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
