import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

from evaluate import get_dataset_id, load_records

from sentimeter import (
    SentimentAnalyzer,
    __version__,
    build_config_hash,
)
from sentimeter.datasets import available_datasets
from sentimeter.evaluation.experiments import optimize_thresholds
from sentimeter.integrations.mysql import (
    MySQLConfig,
    MySQLRepository,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dataset",
        choices=("all", *available_datasets()),
        default="all",
    )

    parser.add_argument(
        "--library-version",
        default=__version__,
    )

    parser.add_argument("--config-hash", default=None)
    parser.add_argument("--seed", type=int, default=42)

    args = parser.parse_args()

    analyzer = SentimentAnalyzer()

    config_hash = (
        args.config_hash
        if args.config_hash is not None
        else build_config_hash(analyzer)
    )

    repository = MySQLRepository(MySQLConfig.from_env(PROJECT_ROOT / ".env"))

    timestamp = datetime.now(UTC)

    output_dir = (
        PROJECT_ROOT
        / "reports"
        / "experiments"
        / timestamp.strftime("%Y%m%dT%H%M%S%fZ")
    )

    output_dir.mkdir(parents=True, exist_ok=False)

    names = available_datasets() if args.dataset == "all" else (args.dataset,)

    for name in names:
        records = load_records(
            repository,
            get_dataset_id(repository, name),
            engine=analyzer.engine.name,
            library_version=args.library_version,
            config_hash=config_hash,
        )

        report = optimize_thresholds(
            records,
            random_seed=args.seed,
        )

        report.update(
            {
                "dataset": name,
                "engine": analyzer.engine.name,
                "library_version": args.library_version,
                "config_hash": config_hash,
            }
        )

        (output_dir / f"{name}.json").write_text(
            json.dumps(report, indent=2),
            encoding="utf-8",
        )

        print(f"Dataset: {name}")
        print(f"Best thresholds: {report['best_thresholds']}")
        print(f"Macro F1 improvement: {report['macro_f1_improvement']:.4f}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
