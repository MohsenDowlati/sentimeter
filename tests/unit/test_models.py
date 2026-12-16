import json
from dataclasses import FrozenInstanceError, replace

import pytest

from sentimeter.exceptions import InvalidConfigurationError
from sentimeter.models import (
    SentimentLabel,
    SentimentResult,
    SentimentThresholds,
)


@pytest.fixture
def sentiment_result() -> SentimentResult:
    return SentimentResult(
        label=SentimentLabel.POSITIVE,
        positive=0.65,
        negative=0.05,
        neutral=0.30,
        compound=0.82,
        engine="test-engine",
    )


def test_sentiment_label_values() -> None:

    assert SentimentLabel.POSITIVE.value == "positive"
    assert SentimentLabel.NEGATIVE.value == "negative"
    assert SentimentLabel.NEUTRAL.value == "neutral"


def test_sentiment_label_string_compatibility() -> None:

    assert SentimentLabel.POSITIVE == "positive"
    assert isinstance(SentimentLabel.NEUTRAL, str)


def test_sentiment_label_from_string() -> None:

    assert SentimentLabel("negative") is SentimentLabel.NEGATIVE


def test_invalid_sentiment_label() -> None:

    with pytest.raises(ValueError):
        SentimentLabel("unknown")


def test_default_thresholds() -> None:

    thresholds = SentimentThresholds()

    assert thresholds.negative == -0.05
    assert thresholds.positive == 0.05


@pytest.mark.parametrize(
    ("compound", "expected"),
    [
        (-1.0, SentimentLabel.NEGATIVE),
        (-0.50, SentimentLabel.NEGATIVE),
        (-0.05, SentimentLabel.NEGATIVE),
        (-0.049, SentimentLabel.NEUTRAL),
        (0.0, SentimentLabel.NEUTRAL),
        (0.049, SentimentLabel.NEUTRAL),
        (0.05, SentimentLabel.POSITIVE),
        (0.50, SentimentLabel.POSITIVE),
        (1.0, SentimentLabel.POSITIVE),
    ],
)
def test_default_classification(
    compound: float,
    expected: SentimentLabel,
) -> None:

    thresholds = SentimentThresholds()

    assert thresholds.classify(compound) is expected


def test_custom_thresholds() -> None:

    thresholds = SentimentThresholds(
        negative=-0.20,
        positive=0.20,
    )

    assert thresholds.classify(-0.10) is SentimentLabel.NEUTRAL
    assert thresholds.classify(0.10) is SentimentLabel.NEUTRAL
    assert thresholds.classify(-0.20) is SentimentLabel.NEGATIVE
    assert thresholds.classify(0.20) is SentimentLabel.POSITIVE


@pytest.mark.parametrize(
    ("negative", "positive"),
    [
        (-1.1, 0.05),
        (0.10, 0.05),
        (-0.05, 1.1),
        (-0.05, -0.10),
        (0.0, 0.0),
        (float("nan"), 0.05),
        (-0.05, float("inf")),
        (False, 0.05),
    ],
)
def test_invalid_thresholds(
    negative: float,
    positive: float,
) -> None:

    with pytest.raises(InvalidConfigurationError):
        SentimentThresholds(
            negative=negative,
            positive=positive,
        )


@pytest.mark.parametrize(
    "compound",
    [
        -1.1,
        1.1,
        float("nan"),
        float("inf"),
        float("-inf"),
        True,
    ],
)
def test_invalid_compound_classification(
    compound: float,
) -> None:

    thresholds = SentimentThresholds()

    with pytest.raises(ValueError):
        thresholds.classify(compound)


def test_thresholds_are_immutable() -> None:

    thresholds = SentimentThresholds()

    with pytest.raises(FrozenInstanceError):
        thresholds.positive = 0.20


def test_valid_sentiment_result(
    sentiment_result: SentimentResult,
) -> None:

    assert sentiment_result.label is SentimentLabel.POSITIVE
    assert sentiment_result.positive == 0.65
    assert sentiment_result.negative == 0.05
    assert sentiment_result.neutral == 0.30
    assert sentiment_result.compound == 0.82
    assert sentiment_result.engine == "test-engine"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("positive", -0.1),
        ("positive", 1.1),
        ("negative", -0.1),
        ("negative", 1.1),
        ("neutral", -0.1),
        ("neutral", 1.1),
        ("compound", -1.1),
        ("compound", 1.1),
        ("compound", float("nan")),
        ("positive", float("inf")),
        ("neutral", True),
        ("engine", ""),
        ("engine", "   "),
        ("engine", None),
        ("label", "unknown"),
        ("label", "positive"),
    ],
)
def test_invalid_sentiment_result(
    sentiment_result: SentimentResult,
    field: str,
    value: object,
) -> None:

    with pytest.raises(ValueError):
        replace(sentiment_result, **{field: value})


def test_sentiment_result_is_immutable(
    sentiment_result: SentimentResult,
) -> None:

    with pytest.raises(FrozenInstanceError):
        sentiment_result.compound = 0.50


def test_sentiment_result_to_dict(
    sentiment_result: SentimentResult,
) -> None:

    assert sentiment_result.to_dict() == {
        "label": "positive",
        "positive": 0.65,
        "negative": 0.05,
        "neutral": 0.30,
        "compound": 0.82,
        "engine": "test-engine",
    }


def test_sentiment_result_json_serialization(
    sentiment_result: SentimentResult,
) -> None:

    serialized = json.dumps(sentiment_result.to_dict())
    deserialized = json.loads(serialized)

    assert deserialized["label"] == "positive"
    assert deserialized["compound"] == 0.82


def test_sentiment_result_without_instance_dict(
    sentiment_result: SentimentResult,
) -> None:

    assert not hasattr(sentiment_result, "__dict__")
