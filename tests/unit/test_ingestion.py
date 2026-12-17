from unittest.mock import MagicMock

import pytest

from sentimeter.datasets import (
    DatasetIngestor,
    IngestionStats,
    TwitterEntityAdapter,
)
from sentimeter.integrations.mysql import MySQLRepository


@pytest.fixture
def adapter(tmp_path):
    (tmp_path / "twitter_training.csv").write_text(
        "1,Game,Positive,Amazing game!\n"
        "2,Game,Negative,Terrible game.\n"
        "3,Game,Irrelevant,Unrelated text\n"
        "4,Game,Neutral,\n",
        encoding="utf-8",
    )

    (tmp_path / "twitter_validation.csv").write_text(
        "5,Game,Neutral,The game was released.\n",
        encoding="utf-8",
    )

    return TwitterEntityAdapter(tmp_path)


@pytest.fixture
def repository():
    repository = MagicMock(spec=MySQLRepository)

    repository.get_or_create_dataset.return_value = 1

    repository.insert_posts.side_effect = lambda dataset_id, posts: len(posts)

    return repository


def test_ingestion_statistics(
    adapter,
    repository,
):
    ingestor = DatasetIngestor(
        repository,
        batch_size=2,
    )

    stats = ingestor.ingest(adapter)

    assert stats.rows_read == 5
    assert stats.valid_rows == 4
    assert stats.invalid_rows == 1
    assert stats.unlabeled_rows == 1

    assert stats.inserted_rows == 4
    assert stats.duplicate_rows == 0

    assert stats.label_counts == {
        "positive": 1,
        "negative": 1,
        "neutral": 1,
        "unlabeled": 1,
    }

    assert len(stats.error_samples) == 1


def test_batch_processing(adapter, repository):
    batches = []

    def capture_batch(dataset_id, posts):
        batches.append(list(posts))
        return len(posts)

    repository.insert_posts.side_effect = capture_batch

    ingestor = DatasetIngestor(
        repository,
        batch_size=3,
    )

    stats = ingestor.ingest(adapter)

    assert len(batches) == 2

    assert len(batches[0]) == 3
    assert len(batches[1]) == 1

    assert stats.inserted_rows == 4


def test_duplicate_statistics(adapter, repository):
    repository.insert_posts.side_effect = lambda dataset_id, posts: 0

    ingestor = DatasetIngestor(repository)

    stats = ingestor.ingest(adapter)

    assert stats.valid_rows == 4
    assert stats.inserted_rows == 0
    assert stats.duplicate_rows == 4


@pytest.mark.parametrize(
    "batch_size",
    [0, -1, 10001, True, "1000"],
)
def test_invalid_batch_size(repository, batch_size):
    with pytest.raises(ValueError):
        DatasetIngestor(
            repository,
            batch_size=batch_size,
        )


def test_statistics_serialization(adapter, repository):
    stats = DatasetIngestor(repository).ingest(adapter)

    result = stats.to_dict()

    assert result["dataset"] == "twitter-entity"

    assert result["rows_read"] == 5

    assert isinstance(
        result["label_counts"],
        dict,
    )

    assert "rows_per_second" in result


def test_zero_elapsed_time():
    stats = IngestionStats(
        dataset="example",
        expected_rows=0,
    )

    assert stats.rows_per_second == 0.0


def test_database_failure_propagates(adapter, repository):
    repository.insert_posts.side_effect = RuntimeError("Database failure")

    with pytest.raises(RuntimeError):
        DatasetIngestor(repository).ingest(adapter)
