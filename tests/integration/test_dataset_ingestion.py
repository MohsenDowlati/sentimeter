from dataclasses import replace
from pathlib import Path
from uuid import uuid4

import pytest

from sentimeter.datasets import (
    DatasetIngestor,
    TwitterAirlineAdapter,
    TwitterEntityAdapter,
    UCIReviewsAdapter,
)
from sentimeter.integrations.mysql import (
    MySQLConfig,
    MySQLRepository,
)

pytest.importorskip("mysql.connector")
pytest.importorskip("dotenv")

pytestmark = pytest.mark.integration

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def repository():
    return MySQLRepository(MySQLConfig.from_env(PROJECT_ROOT / ".env"))


@pytest.fixture(
    params=[
        "twitter-entity",
        "twitter-airline",
        "uci-reviews",
    ]
)
def dataset_fixture(request, tmp_path):
    name = request.param

    if name == "twitter-entity":
        (tmp_path / "twitter_training.csv").write_text(
            "1,Game,Positive,Excellent game!\n2,Game,Irrelevant,Other topic\n",
            encoding="utf-8",
        )

        (tmp_path / "twitter_validation.csv").write_text(
            "3,Game,Negative,Terrible game.\n",
            encoding="utf-8",
        )

        base_class = TwitterEntityAdapter
        expected = 3

    elif name == "twitter-airline":
        (tmp_path / "Tweets.csv").write_text(
            "tweet_id,airline,airline_sentiment,text\n"
            "1,Delta,positive,Excellent flight!\n"
            "2,United,negative,Terrible service.\n"
            "3,American,neutral,The flight arrived.\n",
            encoding="utf-8",
        )

        base_class = TwitterAirlineAdapter
        expected = 3

    else:
        for filename in (
            "amazon_cells_labelled.txt",
            "imdb_labelled.txt",
            "yelp_labelled.txt",
        ):
            (tmp_path / filename).write_text(
                "Excellent!\t1\nTerrible.\t0\n",
                encoding="utf-8",
            )

        base_class = UCIReviewsAdapter
        expected = 6

    unique_name = f"__ingestion_test_{uuid4().hex}"

    class TemporaryAdapter(base_class):
        @property
        def metadata(self):
            return replace(
                super().metadata,
                name=unique_name,
                expected_rows=expected,
            )

    return TemporaryAdapter(tmp_path), expected


def test_dataset_ingestion(
    repository,
    dataset_fixture,
):
    adapter, expected = dataset_fixture

    metadata = adapter.metadata

    dataset_id = repository.get_or_create_dataset(
        name=metadata.name,
        source_url=metadata.source_url,
    )

    try:
        ingestor = DatasetIngestor(
            repository,
            batch_size=2,
        )

        first = ingestor.ingest(adapter)

        assert first.inserted_rows == expected
        assert first.invalid_rows == 0

        assert repository.count_posts(dataset_id) == expected

        second = ingestor.ingest(adapter)

        assert second.inserted_rows == 0
        assert second.duplicate_rows == expected

        assert repository.count_posts(dataset_id) == expected

        posts = repository.fetch_posts(dataset_id)

        assert len(posts) == expected

        assert all(post.raw_text for post in posts)

    finally:
        with repository.transaction() as cursor:
            cursor.execute(
                "DELETE FROM posts WHERE dataset_id = %s",
                (dataset_id,),
            )

            cursor.execute(
                "DELETE FROM datasets WHERE id = %s",
                (dataset_id,),
            )
