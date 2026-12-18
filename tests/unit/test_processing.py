from unittest.mock import MagicMock, patch

import pytest

from sentimeter import (
    DatabaseError,
    SentimentAnalyzer,
    SentimentEngineError,
    SentimentLabel,
)
from sentimeter.integrations.mysql import (
    MySQLRepository,
    StoredPost,
)
from sentimeter.processing import (
    AnalysisStats,
    BatchAnalyzer,
)


def make_post(
    post_id: int,
    text: str = "Amazing product!",
) -> StoredPost:
    return StoredPost(
        id=post_id,
        dataset_id=1,
        source_record_key=str(post_id),
        raw_text=text,
        entity="Example",
        original_label=None,
        ground_truth=None,
    )


@pytest.fixture
def repository():
    return MagicMock(spec=MySQLRepository)


@pytest.fixture(scope="module")
def analyzer():
    return SentimentAnalyzer()


def test_process_multiple_batches(repository, analyzer):
    repository.fetch_unprocessed_posts.side_effect = [
        [
            make_post(1, "Amazing product!"),
            make_post(2, "Terrible service."),
        ],
        [
            make_post(3, "The table is wooden."),
        ],
        [],
    ]

    repository.save_results.side_effect = [2, 1]

    processor = BatchAnalyzer(
        repository,
        analyzer,
        batch_size=2,
    )

    stats = processor.run(1)

    assert stats.batches == 2
    assert stats.processed_rows == 3
    assert stats.analyzed_rows == 3
    assert stats.inserted_rows == 3
    assert stats.skipped_rows == 0
    assert stats.last_post_id == 3

    first_batch = repository.save_results.call_args_list[0].args[0]

    assert first_batch[0].result.label is SentimentLabel.POSITIVE
    assert first_batch[1].result.label is SentimentLabel.NEGATIVE


def test_keyset_pagination(repository, analyzer):
    repository.fetch_unprocessed_posts.side_effect = [
        [make_post(10)],
        [make_post(20)],
        [],
    ]

    repository.save_results.return_value = 1

    processor = BatchAnalyzer(
        repository,
        analyzer,
        batch_size=1,
    )

    processor.run(1)

    calls = repository.fetch_unprocessed_posts.call_args_list

    checkpoints = [call.kwargs["after_id"] for call in calls]

    assert checkpoints == [0, 10, 20]


def test_invalid_text_is_skipped(repository, analyzer):
    repository.fetch_unprocessed_posts.side_effect = [
        [
            make_post(1, "@username"),
            make_post(2, "Excellent product!"),
        ],
        [],
    ]

    repository.save_results.return_value = 1

    processor = BatchAnalyzer(
        repository,
        analyzer,
    )

    stats = processor.run(1)

    assert stats.processed_rows == 2
    assert stats.skipped_rows == 1
    assert stats.analyzed_rows == 1
    assert stats.inserted_rows == 1

    assert stats.errors[0]["post_id"] == 1

    records = repository.save_results.call_args.args[0]

    assert len(records) == 1
    assert records[0].post_id == 2


def test_all_records_invalid(repository, analyzer):
    repository.fetch_unprocessed_posts.side_effect = [
        [make_post(5, "@username")],
        [],
    ]

    repository.save_results.return_value = 0

    stats = BatchAnalyzer(
        repository,
        analyzer,
    ).run(1)

    assert stats.skipped_rows == 1
    assert stats.inserted_rows == 0
    assert stats.last_post_id == 5


def test_no_pending_posts(repository, analyzer):
    repository.fetch_unprocessed_posts.return_value = []

    stats = BatchAnalyzer(
        repository,
        analyzer,
    ).run(1)

    assert stats.processed_rows == 0
    assert stats.inserted_rows == 0
    assert stats.batches == 0

    repository.save_results.assert_not_called()


def test_duplicate_prediction_statistics(
    repository,
    analyzer,
):
    repository.fetch_unprocessed_posts.side_effect = [
        [make_post(1), make_post(2)],
        [],
    ]

    repository.save_results.return_value = 1

    stats = BatchAnalyzer(
        repository,
        analyzer,
    ).run(1)

    assert stats.analyzed_rows == 2
    assert stats.inserted_rows == 1
    assert stats.duplicate_rows == 1


def test_database_failure_propagates(
    repository,
    analyzer,
):
    repository.fetch_unprocessed_posts.return_value = [make_post(1)]

    repository.save_results.side_effect = DatabaseError("Database unavailable")

    with pytest.raises(DatabaseError):
        BatchAnalyzer(repository, analyzer).run(1)


def test_engine_failure_propagates(
    repository,
    analyzer,
):
    repository.fetch_unprocessed_posts.return_value = [make_post(1)]

    with (
        patch.object(
            analyzer.engine,
            "analyze",
            side_effect=SentimentEngineError("Engine failed"),
        ),
        pytest.raises(SentimentEngineError),
    ):
        BatchAnalyzer(
            repository,
            analyzer,
        ).run(1)

    repository.save_results.assert_not_called()


@pytest.mark.parametrize(
    "batch_size",
    [0, -1, 10001, True, "1000"],
)
def test_invalid_batch_size(
    repository,
    analyzer,
    batch_size,
):
    with pytest.raises(ValueError):
        BatchAnalyzer(
            repository,
            analyzer,
            batch_size=batch_size,
        )


def test_statistics_serialization(
    repository,
    analyzer,
):
    repository.fetch_unprocessed_posts.return_value = []

    stats = BatchAnalyzer(
        repository,
        analyzer,
    ).run(1)

    result = stats.to_dict()

    assert result["dataset_id"] == 1
    assert result["engine"] == "vader"
    assert len(result["config_hash"]) == 64
    assert "rows_per_second" in result


def test_zero_elapsed_time():
    stats = AnalysisStats(
        dataset_id=1,
        engine="vader",
        library_version="0.2.0",
        config_hash="a" * 64,
    )

    assert stats.rows_per_second == 0.0
