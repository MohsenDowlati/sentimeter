from pathlib import Path
from uuid import uuid4

import pytest

from sentimeter import (
    DatabaseError,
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

pytest.importorskip("mysql.connector")
pytest.importorskip("dotenv")

pytestmark = pytest.mark.integration

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def repository() -> MySQLRepository:
    config = MySQLConfig.from_env(PROJECT_ROOT / ".env")

    return MySQLRepository(config)


@pytest.fixture
def dataset_id(repository) -> int:
    name = f"__repository_test_{uuid4().hex}"

    identifier = repository.get_or_create_dataset(
        name=name,
        source_url="https://example.com/test",
        description="Temporary integration test",
    )

    try:
        yield identifier

    finally:
        with repository.transaction() as cursor:
            cursor.execute(
                """
                DELETE sr
                FROM sentiment_results AS sr
                INNER JOIN posts AS p
                    ON p.id = sr.post_id
                WHERE p.dataset_id = %s
                """,
                (identifier,),
            )

            cursor.execute(
                """
                DELETE FROM posts
                WHERE dataset_id = %s
                """,
                (identifier,),
            )

            cursor.execute(
                """
                DELETE FROM datasets
                WHERE id = %s
                """,
                (identifier,),
            )


@pytest.fixture
def sample_posts() -> list[PostRecord]:
    return [
        PostRecord(
            source_record_key="001",
            raw_text="Amazing product! 😍",
            entity="Sentimeter",
            original_label="Positive",
            ground_truth=SentimentLabel.POSITIVE,
        ),
        PostRecord(
            source_record_key="002",
            raw_text="Terrible service.",
            entity="Sentimeter",
            original_label="Negative",
            ground_truth=SentimentLabel.NEGATIVE,
        ),
        PostRecord(
            source_record_key="003",
            raw_text="The package arrived today.",
            entity="Sentimeter",
            original_label="Neutral",
            ground_truth=SentimentLabel.NEUTRAL,
        ),
    ]


def test_repository_ping(repository) -> None:
    assert repository.ping() is True


def test_dataset_registration_is_idempotent(
    repository,
    dataset_id,
) -> None:
    with repository.transaction() as cursor:
        cursor.execute(
            """
            SELECT name, source_url
            FROM datasets
            WHERE id = %s
            """,
            (dataset_id,),
        )

        row = cursor.fetchone()

    existing_id = repository.get_or_create_dataset(
        name=row["name"],
        source_url=row["source_url"],
    )

    assert existing_id == dataset_id


def test_insert_and_fetch_posts(
    repository,
    dataset_id,
    sample_posts,
) -> None:
    inserted = repository.insert_posts(
        dataset_id,
        sample_posts,
    )

    assert inserted == 3
    assert repository.count_posts(dataset_id) == 3

    stored = repository.fetch_posts(dataset_id)

    assert len(stored) == 3
    assert stored[0].raw_text == sample_posts[0].raw_text

    assert stored[0].ground_truth is SentimentLabel.POSITIVE


def test_duplicate_posts_are_not_inserted(
    repository,
    dataset_id,
    sample_posts,
) -> None:
    first = repository.insert_posts(
        dataset_id,
        sample_posts,
    )

    second = repository.insert_posts(
        dataset_id,
        sample_posts,
    )

    assert first == 3
    assert second == 0
    assert repository.count_posts(dataset_id) == 3


def test_duplicate_post_preserves_original(
    repository,
    dataset_id,
) -> None:
    original = PostRecord(
        source_record_key="001",
        raw_text="Original text",
    )

    changed = PostRecord(
        source_record_key="001",
        raw_text="Changed text",
    )

    repository.insert_posts(
        dataset_id,
        [original],
    )

    repository.insert_posts(
        dataset_id,
        [changed],
    )

    posts = repository.fetch_posts(dataset_id)

    assert len(posts) == 1
    assert posts[0].raw_text == "Original text"


def test_keyset_pagination(
    repository,
    dataset_id,
    sample_posts,
) -> None:
    repository.insert_posts(
        dataset_id,
        sample_posts,
    )

    first_page = repository.fetch_posts(
        dataset_id,
        limit=2,
    )

    second_page = repository.fetch_posts(
        dataset_id,
        limit=2,
        after_id=first_page[-1].id,
    )

    assert len(first_page) == 2
    assert len(second_page) == 1

    assert second_page[0].id > first_page[-1].id


def test_nullable_labels(
    repository,
    dataset_id,
) -> None:
    repository.insert_posts(
        dataset_id,
        [
            PostRecord(
                source_record_key="irrelevant-001",
                raw_text="Unrelated topic",
                original_label="Irrelevant",
            )
        ],
    )

    post = repository.fetch_posts(dataset_id)[0]

    assert post.original_label == "Irrelevant"
    assert post.ground_truth is None


def test_save_analysis_results(
    repository,
    dataset_id,
    sample_posts,
) -> None:
    repository.insert_posts(
        dataset_id,
        sample_posts,
    )

    analyzer = SentimentAnalyzer()
    config_hash = build_config_hash(analyzer)

    posts = repository.fetch_posts(dataset_id)

    records = [
        AnalysisRecord(
            post_id=post.id,
            cleaned_text=(analyzer.preprocessor.preprocess(post.raw_text)),
            result=analyzer.analyze(post.raw_text),
            config_hash=config_hash,
        )
        for post in posts
    ]

    inserted = repository.save_results(records)

    assert inserted == 3
    assert repository.count_results(dataset_id) == 3

    duplicate_insert = repository.save_results(records)

    assert duplicate_insert == 0
    assert repository.count_results(dataset_id) == 3


def test_unprocessed_posts(
    repository,
    dataset_id,
    sample_posts,
) -> None:
    repository.insert_posts(
        dataset_id,
        sample_posts,
    )

    analyzer = SentimentAnalyzer()
    config_hash = build_config_hash(analyzer)

    posts = repository.fetch_unprocessed_posts(
        dataset_id,
        engine="vader",
        library_version=__version__,
        config_hash=config_hash,
    )

    assert len(posts) == 3

    post = posts[0]

    repository.save_results(
        [
            AnalysisRecord(
                post_id=post.id,
                cleaned_text=(analyzer.preprocessor.preprocess(post.raw_text)),
                result=analyzer.analyze(post.raw_text),
                config_hash=config_hash,
            )
        ]
    )

    remaining = repository.fetch_unprocessed_posts(
        dataset_id,
        engine="vader",
        library_version=__version__,
        config_hash=config_hash,
    )

    assert len(remaining) == 2

    assert post.id not in {item.id for item in remaining}

    different_config = repository.fetch_unprocessed_posts(
        dataset_id,
        engine="vader",
        library_version=__version__,
        config_hash="b" * 64,
    )

    assert len(different_config) == 3


def test_transaction_rollback(
    repository,
    dataset_id,
) -> None:
    with pytest.raises(RuntimeError), repository.transaction() as cursor:
        cursor.execute(
            """
                INSERT INTO posts (
                    dataset_id,
                    source_record_key,
                    raw_text
                )
                VALUES (%s, %s, %s)
                """,
            (
                dataset_id,
                "rollback-001",
                "Temporary record",
            ),
        )

        raise RuntimeError("Force transaction rollback")

    assert repository.count_posts(dataset_id) == 0


def test_database_error_translation(
    repository,
    dataset_id,
) -> None:
    with pytest.raises(DatabaseError), repository.transaction() as cursor:
        cursor.execute(
            """
                INSERT INTO posts (
                    dataset_id,
                    source_record_key,
                    raw_text,
                    ground_truth
                )
                VALUES (%s, %s, %s, %s)
                """,
            (
                dataset_id,
                "invalid-001",
                "Example text",
                "invalid-label",
            ),
        )

    assert repository.count_posts(dataset_id) == 0
