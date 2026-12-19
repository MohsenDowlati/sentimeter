import argparse
import json
import platform
from datetime import UTC, datetime
from pathlib import Path

from evaluate import get_dataset_id

from sentimeter import (
    InvalidTextError,
    SentimentAnalyzer,
    __version__,
    build_config_hash,
)
from sentimeter.datasets import available_datasets
from sentimeter.evaluation.benchmark import benchmark_analyzer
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
        "--sample-size",
        type=int,
        default=1000,
    )

    parser.add_argument(
        "--repetitions",
        type=int,
        default=3,
    )

    args = parser.parse_args()

    if not 1 <= args.sample_size <= 10000:
        parser.error("Sample size must be between 1 and 10000.")

    repository = MySQLRepository(MySQLConfig.from_env(PROJECT_ROOT / ".env"))

    analyzer = SentimentAnalyzer()

    timestamp = datetime.now(UTC)

    output_dir = (
        PROJECT_ROOT / "reports" / "benchmarks" / timestamp.strftime("%Y%m%dT%H%M%S%fZ")
    )

    output_dir.mkdir(parents=True, exist_ok=False)

    names = available_datasets() if args.dataset == "all" else (args.dataset,)

    for name in names:
        posts = repository.fetch_posts(
            get_dataset_id(repository, name),
            limit=args.sample_size,
        )

        texts = []
        skipped = 0

        for post in posts:
            try:
                analyzer.preprocessor.preprocess(post.raw_text)
            except InvalidTextError:
                skipped += 1
                continue

            texts.append(post.raw_text)

        report = benchmark_analyzer(
            texts,
            analyzer,
            repetitions=args.repetitions,
        )

        report.update(
            {
                "dataset": name,
                "engine": analyzer.engine.name,
                "library_version": __version__,
                "config_hash": build_config_hash(analyzer),
                "python_version": platform.python_version(),
                "platform": platform.platform(),
                "processor": platform.processor(),
                "skipped_records": skipped,
                "sampling": "first N posts ordered by post ID",
            }
        )

        (output_dir / f"{name}.json").write_text(
            json.dumps(report, indent=2),
            encoding="utf-8",
        )

        print(
            f"{name}: "
            f"{report['throughput']:.2f} records/sec, "
            f"P95={report['p95_latency_ms']:.4f} ms"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
