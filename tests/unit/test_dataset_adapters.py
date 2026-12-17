import csv

import pytest

from sentimeter import SentimentLabel
from sentimeter.datasets import (
    TwitterAirlineAdapter,
    TwitterEntityAdapter,
    UCIReviewsAdapter,
    available_datasets,
    create_adapter,
)
from sentimeter.datasets.normalization import (
    normalize_label,
    validate_raw_text,
)
from sentimeter.exceptions import (
    DatasetError,
    DatasetFormatError,
)


@pytest.mark.parametrize(
    ("label", "expected"),
    [
        ("Positive", SentimentLabel.POSITIVE),
        ("negative", SentimentLabel.NEGATIVE),
        (" NEUTRAL ", SentimentLabel.NEUTRAL),
    ],
)
def test_text_labels(label, expected):
    assert normalize_label(label) is expected


@pytest.mark.parametrize(
    ("label", "expected"),
    [
        ("1", SentimentLabel.POSITIVE),
        ("0", SentimentLabel.NEGATIVE),
    ],
)
def test_binary_labels(label, expected):
    assert (
        normalize_label(
            label,
            binary=True,
        )
        is expected
    )


def test_irrelevant_label():
    assert (
        normalize_label(
            "Irrelevant",
            allow_irrelevant=True,
        )
        is None
    )


@pytest.mark.parametrize(
    "label",
    ["", "unknown", "mixed", "Irrelevant"],
)
def test_invalid_labels(label):
    with pytest.raises(DatasetFormatError):
        normalize_label(label)


@pytest.mark.parametrize(
    "text",
    [None, "", " ", "\n\t"],
)
def test_missing_text(text):
    with pytest.raises(DatasetFormatError):
        validate_raw_text(text)


def test_original_text_preserved():
    text = "  Amazing product! 😍  "

    assert validate_raw_text(text) == text


def test_oversized_text_rejected():
    with pytest.raises(DatasetFormatError):
        validate_raw_text("😍" * 20000)


def test_twitter_entity_adapter(tmp_path):
    training = tmp_path / "twitter_training.csv"
    validation = tmp_path / "twitter_validation.csv"

    with training.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:
        writer = csv.writer(file)

        writer.writerows(
            [
                ["1", "Game", "Positive", "Excellent game!"],
                ["1", "Game", "Negative", "Terrible game."],
                ["2", "Game", "Irrelevant", "Other topic"],
                ["3", "Game", "Neutral", ""],
                ["4", "Game", "unknown", "Example"],
                ["5", "Game", "Positive", "Great, really!"],
            ]
        )

    validation.write_text(
        "1,Game,Neutral,The game was released.\n",
        encoding="utf-8",
    )

    adapter = TwitterEntityAdapter(tmp_path)

    rows = list(adapter.iter_rows())

    assert len(rows) == 7

    valid = [row.record for row in rows if row.valid]

    assert len(valid) == 5

    assert valid[0].source_record_key == "training:1:1"

    assert valid[1].source_record_key == "training:1:2"

    assert valid[2].ground_truth is None

    assert valid[2].original_label == "Irrelevant"

    assert valid[3].raw_text == "Great, really!"

    assert valid[4].source_record_key == "validation:1:1"


def test_twitter_airline_adapter(tmp_path):
    path = tmp_path / "Tweets.csv"

    with path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:
        writer = csv.writer(file)

        writer.writerow(
            [
                "tweet_id",
                "airline_sentiment",
                "airline",
                "text",
            ]
        )

        writer.writerows(
            [
                [
                    "123456789012345678",
                    "positive",
                    "Delta",
                    "Excellent flight!",
                ],
                [
                    "2",
                    "negative",
                    "United",
                    "Terrible service.",
                ],
                [
                    "3",
                    "neutral",
                    "American",
                    "",
                ],
            ]
        )

    adapter = TwitterAirlineAdapter(tmp_path)

    rows = list(adapter.iter_rows())

    assert len(rows) == 3

    assert rows[0].record.entity == "Delta"

    assert rows[0].record.source_record_key == "123456789012345678"

    assert rows[1].record.ground_truth is SentimentLabel.NEGATIVE

    assert rows[2].valid is False


def test_airline_invalid_header(tmp_path):
    path = tmp_path / "Tweets.csv"

    path.write_text(
        "id,sentiment\n1,positive\n",
        encoding="utf-8",
    )

    adapter = TwitterAirlineAdapter(tmp_path)

    with pytest.raises(DatasetFormatError):
        list(adapter.iter_rows())


def test_uci_reviews_adapter(tmp_path):
    (tmp_path / "amazon_cells_labelled.txt").write_text(
        "Amazing product!\t1\nTerrible quality.\t0\n",
        encoding="utf-8",
    )

    (tmp_path / "imdb_labelled.txt").write_text(
        "\nExcellent movie!\t1\nBoring movie.\t0\n",
        encoding="utf-8",
    )

    (tmp_path / "yelp_labelled.txt").write_text(
        "Great food!\t1\nBad service.\t0\nMalformed row\n",
        encoding="utf-8",
    )

    adapter = UCIReviewsAdapter(tmp_path)

    rows = list(adapter.iter_rows())

    assert len(rows) == 7

    valid = [row.record for row in rows if row.valid]

    assert len(valid) == 6

    assert {record.entity for record in valid} == {"Amazon", "IMDb", "Yelp"}

    assert valid[0].source_record_key == "amazon:1"

    assert valid[2].source_record_key == "imdb:2"

    assert valid[0].original_label == "1"

    assert valid[0].ground_truth is SentimentLabel.POSITIVE

    assert valid[1].ground_truth is SentimentLabel.NEGATIVE

    assert rows[-1].valid is False


def test_missing_dataset_files(tmp_path):
    adapter = TwitterEntityAdapter(tmp_path)

    with pytest.raises(DatasetError):
        adapter.validate_files()


def test_available_datasets():
    assert set(available_datasets()) == {
        "twitter-entity",
        "twitter-airline",
        "uci-reviews",
    }


@pytest.mark.parametrize(
    ("name", "adapter_class"),
    [
        ("twitter-entity", TwitterEntityAdapter),
        ("twitter-airline", TwitterAirlineAdapter),
        ("uci-reviews", UCIReviewsAdapter),
    ],
)
def test_registry(name, adapter_class, tmp_path):
    adapter = create_adapter(name, tmp_path)

    assert isinstance(adapter, adapter_class)


def test_unknown_dataset(tmp_path):
    with pytest.raises(DatasetError):
        create_adapter("unknown", tmp_path)


def test_iter_posts_skips_invalid_rows(tmp_path):
    (tmp_path / "twitter_training.csv").write_text(
        "1,Game,Positive,Great game!\n2,Game,Negative,\n",
        encoding="utf-8",
    )

    (tmp_path / "twitter_validation.csv").write_text(
        "3,Game,Neutral,Example text\n",
        encoding="utf-8",
    )

    adapter = TwitterEntityAdapter(tmp_path)

    posts = list(adapter.iter_posts())

    assert len(posts) == 2
