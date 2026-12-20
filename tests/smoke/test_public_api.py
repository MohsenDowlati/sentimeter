import pytest

from sentimeter import (
    SentimentAnalyzer,
    SentimentLabel,
    __version__,
)

pytestmark = pytest.mark.smoke


def test_package_version():
    assert isinstance(__version__, str)
    assert __version__


def test_analyzer_initialization():
    analyzer = SentimentAnalyzer()

    assert analyzer is not None


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "I absolutely love this wonderful product!",
            SentimentLabel.POSITIVE,
        ),
        (
            "This is terrible and disappointing.",
            SentimentLabel.NEGATIVE,
        ),
        (
            "The table is wooden.",
            SentimentLabel.NEUTRAL,
        ),
    ],
)
def test_public_sentiment_analysis(text, expected):
    analyzer = SentimentAnalyzer()

    result = analyzer.analyze(text)

    assert result.label == expected


def test_compound_score_range():
    analyzer = SentimentAnalyzer()

    result = analyzer.analyze("This product is absolutely amazing!")

    assert -1.0 <= result.compound <= 1.0
