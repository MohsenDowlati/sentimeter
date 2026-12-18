from pathlib import Path
from uuid import uuid4

import pytest

from sentimeter import (
    SentimentAnalyzer,
    SentimentLabel,
    build_config_hash,
)
from sentimeter.integrations.mysql import (
    AnalysisRecord,
    MySQLConfig,
    MySQLRepository,
    PostRecord,
)
from sentimeter.processing import BatchAnalyzer

pytest.importorskip("mysql.connector")
pytest.importorskip("dotenv")

pytestmark = pytest.mark.integration

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def repository():
    return MySQLRepository(MySQLConfig.from_env(PROJECT_ROOT / ".env"))


@pytest.fixture
def dataset_id(repository):
    identifier = repository.get_or_create_dataset(
        name=f"__batch_test_{uuid4().hex}",
        source_url="https://example.com/test",
        description="Temporary batch processing test data",
    )

    try:
        yield identifier

    finally:
        with repository.transaction() as cursor:
            cursor.execute(
                """
                DELETE sr
                FROM sentiment_results AS sr
                INNER JOIN posts AS p ON p.id = sr.post_id
                WHERE p.dataset_id = %s
                """,
                (identifier,),
            )

            cursor.execute(
                "DELETE FROM posts WHERE dataset_id = %s",
                (identifier,),
            )

            cursor.execute(
                "DELETE FROM datasets WHERE id = %s",
                (identifier,),
            )


def test_batch_analysis_and_resume(repository, dataset_id):
    repository.insert_posts(
        dataset_id,
        [
            PostRecord(
                source_record_key="001",
                raw_text="Excellent product!",
                ground_truth=SentimentLabel.POSITIVE,
            ),
            PostRecord(
                source_record_key="002",
                raw_text="Terrible service.",
                ground_truth=SentimentLabel.NEGATIVE,
            ),
            PostRecord(
                source_record_key="003",
                raw_text="The table is wooden.",
                ground_truth=SentimentLabel.NEUTRAL,
            ),
            PostRecord(
                source_record_key="004",
                raw_text="@username",
            ),
        ],
    )

    processor = BatchAnalyzer(
        repository,
        batch_size=2,
    )

    first = processor.run(dataset_id)

    assert first.processed_rows == 4
    assert first.analyzed_rows == 3
    assert first.inserted_rows == 3
    assert first.skipped_rows == 1

    assert repository.count_results(dataset_id) == 3

    second = processor.run(dataset_id)

    assert second.processed_rows == 1
    assert second.analyzed_rows == 0
    assert second.inserted_rows == 0
    assert second.skipped_rows == 1

    assert repository.count_results(dataset_id) == 3

    repository.insert_posts(
        dataset_id,
        [
            PostRecord(
                source_record_key="005",
                raw_text="Amazing experience!",
            )
        ],
    )

    third = processor.run(dataset_id)

    assert third.inserted_rows == 1
    assert repository.count_results(dataset_id) == 4


def test_mixed_duplicate_and_new_predictions(
    repository,
    dataset_id,
):
    repository.insert_posts(
        dataset_id,
        [
            PostRecord(
                source_record_key="001",
                raw_text="Excellent product!",
            ),
            PostRecord(
                source_record_key="002",
                raw_text="Terrible quality.",
            ),
        ],
    )

    analyzer = SentimentAnalyzer()
    config_hash = build_config_hash(analyzer)

    records = []

    for post in repository.fetch_posts(dataset_id):
        cleaned = analyzer.preprocessor.preprocess(post.raw_text)

        records.append(
            AnalysisRecord(
                post_id=post.id,
                cleaned_text=cleaned,
                result=analyzer.engine.analyze(cleaned),
                config_hash=config_hash,
            )
        )

    first = repository.save_results([records[0]])

    assert first == 1

    mixed = repository.save_results(records)

    assert mixed == 1
    assert repository.count_results(dataset_id) == 2

    repeated = repository.save_results(records)

    assert repeated == 0
    assert repository.count_results(dataset_id) == 2
