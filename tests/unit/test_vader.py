from unittest.mock import patch

import pytest

from sentimeter import (
    InvalidConfigurationError,
    InvalidTextError,
    SentimentEngine,
    SentimentEngineError,
    SentimentLabel,
    SentimentResult,
    SentimentThresholds,
    VaderEngine,
)


@pytest.fixture(scope="module")
def engine() -> VaderEngine:
    return VaderEngine()


def test_engine_interface(engine: VaderEngine) -> None:
    assert isinstance(engine, SentimentEngine)


def test_engine_name(engine: VaderEngine) -> None:
    assert engine.name == "vader"


def test_default_thresholds(engine: VaderEngine) -> None:
    assert engine.thresholds == SentimentThresholds()


def test_custom_thresholds() -> None:
    thresholds = SentimentThresholds(
        negative=-0.20,
        positive=0.20,
    )

    engine = VaderEngine(thresholds=thresholds)

    assert engine.thresholds is thresholds


def test_invalid_threshold_configuration() -> None:
    with pytest.raises(InvalidConfigurationError):
        VaderEngine(thresholds={})


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("I absolutely love this!", SentimentLabel.POSITIVE),
        ("This product is amazing!", SentimentLabel.POSITIVE),
        ("Excellent service!", SentimentLabel.POSITIVE),
        ("I hate this product.", SentimentLabel.NEGATIVE),
        ("This is terrible!", SentimentLabel.NEGATIVE),
        ("Awful experience.", SentimentLabel.NEGATIVE),
        ("The table is wooden.", SentimentLabel.NEUTRAL),
        ("The package arrived today.", SentimentLabel.NEUTRAL),
    ],
)
def test_sentiment_classification(
    engine: VaderEngine,
    text: str,
    expected: SentimentLabel,
) -> None:
    result = engine.analyze(text)

    assert result.label is expected


def test_result_type(engine: VaderEngine) -> None:
    result = engine.analyze("Great product!")

    assert isinstance(result, SentimentResult)
    assert result.engine == "vader"


def test_score_ranges(engine: VaderEngine) -> None:
    result = engine.analyze("I really like this product!")

    assert 0.0 <= result.positive <= 1.0
    assert 0.0 <= result.negative <= 1.0
    assert 0.0 <= result.neutral <= 1.0
    assert -1.0 <= result.compound <= 1.0


def test_component_scores_sum(engine: VaderEngine) -> None:
    result = engine.analyze("This product is very good!")

    total = result.positive + result.negative + result.neutral

    assert total == pytest.approx(1.0, abs=0.002)


def test_positive_compound_score(engine: VaderEngine) -> None:
    result = engine.analyze("I love it!")

    assert result.compound > 0


def test_negative_compound_score(engine: VaderEngine) -> None:
    result = engine.analyze("I hate it!")

    assert result.compound < 0


def test_neutral_compound_score(engine: VaderEngine) -> None:
    result = engine.analyze("The table is wooden.")

    assert result.compound == 0.0


def test_negation_handling(engine: VaderEngine) -> None:
    positive = engine.analyze("This is good.")
    negative = engine.analyze("This is not good.")

    assert positive.compound > 0
    assert negative.compound < 0


def test_punctuation_intensity(engine: VaderEngine) -> None:
    normal = engine.analyze("This is good")
    intense = engine.analyze("This is good!!!")

    assert intense.compound > normal.compound


def test_capitalization_intensity(engine: VaderEngine) -> None:
    normal = engine.analyze("This is good")
    intense = engine.analyze("This is GOOD")

    assert intense.compound > normal.compound


def test_custom_threshold_classification() -> None:
    engine = VaderEngine(
        thresholds=SentimentThresholds(
            negative=-1.0,
            positive=1.0,
        )
    )

    result = engine.analyze("Good product.")

    assert result.label is SentimentLabel.NEUTRAL


@pytest.mark.parametrize(
    "text",
    [
        "",
        " ",
        "\n\t",
        None,
        123,
        True,
        [],
        b"hello",
    ],
)
def test_invalid_text(
    engine: VaderEngine,
    text: object,
) -> None:
    with pytest.raises(InvalidTextError):
        engine.analyze(text)


def test_initialization_failure() -> None:
    with (
        patch(
            "sentimeter.engines.vader.SentimentIntensityAnalyzer",
            side_effect=OSError("Missing lexicon"),
        ),
        pytest.raises(SentimentEngineError) as exc_info,
    ):
        VaderEngine()

    assert isinstance(exc_info.value.__cause__, OSError)


def test_analysis_failure(engine: VaderEngine) -> None:
    with (
        patch.object(
            engine._analyzer,
            "polarity_scores",
            side_effect=RuntimeError("Engine failure"),
        ),
        pytest.raises(SentimentEngineError) as exc_info,
    ):
        engine.analyze("Example text")

    assert isinstance(exc_info.value.__cause__, RuntimeError)


def test_malformed_engine_response(engine: VaderEngine) -> None:
    with (
        patch.object(
            engine._analyzer,
            "polarity_scores",
            return_value={},
        ),
        pytest.raises(SentimentEngineError),
    ):
        engine.analyze("Example text")
