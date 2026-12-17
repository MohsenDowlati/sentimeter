from pathlib import Path

from sentimeter import (
    SentimentAnalyzer,
    SentimentLabel,
    __version__,
    build_config_hash,
)
from sentimeter.integrations.mysql import (
    AnalysisRecord,
    MySQLConfig,
    MySQLRepository,
    PostRecord,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    config = MySQLConfig.from_env(PROJECT_ROOT / ".env")

    repository = MySQLRepository(config)

    analyzer = SentimentAnalyzer()

    config_hash = build_config_hash(analyzer)

    print("Database connectivity:", repository.ping())
    print("Library version:", __version__)
    print("Configuration hash:", config_hash)

    dataset_id = repository.get_or_create_dataset(
        name="sentimeter-example",
        source_url=("https://example.com/sentimeter-demo"),
        description="Synthetic demonstration dataset",
    )

    posts = [
        PostRecord(
            source_record_key="demo-001",
            raw_text="I absolutely love this library!",
            entity="Sentimeter",
            original_label="Positive",
            ground_truth=SentimentLabel.POSITIVE,
        ),
        PostRecord(
            source_record_key="demo-002",
            raw_text="This is a terrible experience.",
            entity="Sentimeter",
            original_label="Negative",
            ground_truth=SentimentLabel.NEGATIVE,
        ),
        PostRecord(
            source_record_key="demo-003",
            raw_text="The package arrived today.",
            entity="Sentimeter",
            original_label="Neutral",
            ground_truth=SentimentLabel.NEUTRAL,
        ),
    ]

    inserted = repository.insert_posts(
        dataset_id,
        posts,
    )

    print("\nNew posts inserted:", inserted)

    pending = repository.fetch_unprocessed_posts(
        dataset_id,
        engine=analyzer.engine.name,
        library_version=__version__,
        config_hash=config_hash,
    )

    records = []

    for post in pending:
        cleaned = analyzer.preprocessor.preprocess(post.raw_text)

        result = analyzer.analyze(post.raw_text)

        record = AnalysisRecord(
            post_id=post.id,
            cleaned_text=cleaned,
            result=result,
            config_hash=config_hash,
        )

        records.append(record)

        print(
            f"{result.label.value.upper():8} {result.compound:+.4f} | {post.raw_text}"
        )

    saved = repository.save_results(records)

    print("\nAnalysis summary")
    print("-" * 50)

    print("New results saved:", saved)

    print(
        "Total posts:",
        repository.count_posts(dataset_id),
    )

    print(
        "Total stored results:",
        repository.count_results(dataset_id),
    )

    remaining = repository.fetch_unprocessed_posts(
        dataset_id,
        engine=analyzer.engine.name,
        library_version=__version__,
        config_hash=config_hash,
    )

    print(
        "Remaining unprocessed posts:",
        len(remaining),
    )


if __name__ == "__main__":
    main()
