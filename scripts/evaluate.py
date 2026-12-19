import argparse
import csv
import json
import logging
from datetime import UTC, datetime
from pathlib import Path

from sklearn.model_selection import train_test_split

from sentimeter import (
    SentimentAnalyzer,
    SentimentLabel,
    SentimeterError,
    __version__,
    build_config_hash,
)
from sentimeter.datasets import available_datasets
from sentimeter.evaluation import (
    EvaluationCoverage,
    EvaluationRecord,
    MajorityClassifier,
    evaluate_predictions,
    evaluate_records,
)
from sentimeter.integrations.mysql import (
    MySQLConfig,
    MySQLRepository,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOGGER = logging.getLogger("sentimeter.evaluate")


def load_records(
    repository: MySQLRepository,
    dataset_id: int,
    *,
    engine: str,
    library_version: str,
    config_hash: str,
) -> list[EvaluationRecord]:

    records = []
    after_id = 0

    while True:
        rows = repository.fetch_evaluation_rows(
            dataset_id,
            engine=engine,
            library_version=library_version,
            config_hash=config_hash,
            limit=1000,
            after_id=after_id,
        )

        if not rows:
            break

        for row in rows:
            records.append(
                EvaluationRecord(
                    post_id=int(row["post_id"]),
                    ground_truth=SentimentLabel(row["ground_truth"]),
                    predicted_label=SentimentLabel(row["predicted_label"]),
                    compound_score=float(row["compound_score"]),
                    entity=row["entity"],
                )
            )

        after_id = rows[-1]["post_id"]

    return records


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
        raise ValueError(f"Dataset {name!r} does not exist.")

    return int(row["id"])


def evaluate_dataset(
    records: list[EvaluationRecord],
    *,
    random_seed: int,
) -> dict:

    calibration, holdout = train_test_split(
        records,
        test_size=0.2,
        random_state=random_seed,
        stratify=[record.ground_truth.value for record in records],
    )

    baseline = MajorityClassifier().fit([record.ground_truth for record in calibration])

    ground_truth = [record.ground_truth for record in holdout]

    vader_metrics = evaluate_records(holdout)

    baseline_metrics = evaluate_predictions(
        ground_truth,
        baseline.predict(len(holdout)),
    )

    return {
        "full_dataset": evaluate_records(records),
        "calibration_count": len(calibration),
        "holdout_count": len(holdout),
        "random_seed": random_seed,
        "majority_label": baseline.label.value,
        "holdout_vader": vader_metrics,
        "holdout_baseline": baseline_metrics,
        "accuracy_improvement": (
            vader_metrics["accuracy"] - baseline_metrics["accuracy"]
        ),
        "macro_f1_improvement": (
            vader_metrics["macro_f1"] - baseline_metrics["macro_f1"]
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate stored sentiment predictions."
    )

    parser.add_argument(
        "--dataset",
        choices=("all", *available_datasets()),
        default="all",
    )

    parser.add_argument(
        "--library-version",
        default=__version__,
    )

    parser.add_argument(
        "--config-hash",
        default=None,
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
    )

    parser.add_argument(
        "--env-file",
        type=Path,
        default=PROJECT_ROOT / ".env",
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=PROJECT_ROOT / "reports" / "evaluation",
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    try:
        analyzer = SentimentAnalyzer()

        config_hash = (
            args.config_hash
            if args.config_hash is not None
            else build_config_hash(analyzer)
        )

        repository = MySQLRepository(MySQLConfig.from_env(args.env_file))

        timestamp = datetime.now(UTC)

        output_dir = args.output_dir / timestamp.strftime("%Y%m%dT%H%M%S%fZ")

        output_dir.mkdir(parents=True, exist_ok=False)

        names = available_datasets() if args.dataset == "all" else (args.dataset,)

        parameters = {
            "engine": analyzer.engine.name,
            "library_version": args.library_version,
            "config_hash": config_hash,
        }

        summary = []

        for name in names:
            LOGGER.info("Evaluating dataset: %s", name)

            dataset_id = get_dataset_id(repository, name)

            coverage = EvaluationCoverage(
                **repository.get_evaluation_coverage(
                    dataset_id,
                    **parameters,
                )
            )

            records = load_records(
                repository,
                dataset_id,
                **parameters,
            )

            if not records:
                raise ValueError(f"No matching evaluation records for {name}.")

            if len(records) != coverage.evaluated_posts:
                raise RuntimeError("Evaluation record count changed during loading.")

            report = evaluate_dataset(
                records,
                random_seed=args.seed,
            )

            report.update(
                {
                    "dataset": name,
                    "created_at": timestamp.isoformat(),
                    "coverage": coverage.to_dict(),
                    **parameters,
                }
            )

            report_path = output_dir / f"{name}.json"

            report_path.write_text(
                json.dumps(report, indent=2),
                encoding="utf-8",
            )

            vader = report["holdout_vader"]
            baseline = report["holdout_baseline"]

            summary.append(
                {
                    "dataset": name,
                    "evaluated_posts": len(records),
                    "holdout_posts": report["holdout_count"],
                    "coverage": coverage.coverage,
                    "vader_accuracy": vader["accuracy"],
                    "vader_macro_f1": vader["macro_f1"],
                    "vader_weighted_f1": vader["weighted_f1"],
                    "baseline_accuracy": baseline["accuracy"],
                    "baseline_macro_f1": baseline["macro_f1"],
                    "accuracy_improvement": (report["accuracy_improvement"]),
                    "macro_f1_improvement": (report["macro_f1_improvement"]),
                }
            )

            LOGGER.info(
                "%s: accuracy=%.4f macro_f1=%.4f baseline_accuracy=%.4f coverage=%.4f",
                name,
                vader["accuracy"],
                vader["macro_f1"],
                baseline["accuracy"],
                coverage.coverage,
            )

        with (output_dir / "summary.csv").open(
            "w",
            encoding="utf-8",
            newline="",
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=list(summary[0]),
            )

            writer.writeheader()
            writer.writerows(summary)

        print(f"Evaluation reports: {output_dir}")

        return 0

    except (
        SentimeterError,
        OSError,
        ValueError,
        RuntimeError,
    ):
        LOGGER.exception("Evaluation failed")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
