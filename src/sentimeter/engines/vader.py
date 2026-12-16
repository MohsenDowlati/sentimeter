"""VADER-based sentiment analysis engine."""

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from sentimeter.engines.base import SentimentEngine
from sentimeter.exceptions import (
    InvalidConfigurationError,
    InvalidTextError,
    SentimentEngineError,
)
from sentimeter.models import SentimentResult, SentimentThresholds


class VaderEngine(SentimentEngine):
    def __init__(
        self,
        thresholds: SentimentThresholds | None = None,
    ) -> None:

        if thresholds is not None and not isinstance(thresholds, SentimentThresholds):
            raise InvalidConfigurationError(
                "Thresholds must be a SentimentThresholds instance."
            )

        self._thresholds = (
            thresholds if thresholds is not None else SentimentThresholds()
        )

        try:
            self._analyzer = SentimentIntensityAnalyzer()
        except Exception as exc:
            raise SentimentEngineError(
                "Failed to initialize the VADER engine."
            ) from exc

    @property
    def name(self) -> str:

        return "vader"

    @property
    def thresholds(self) -> SentimentThresholds:

        return self._thresholds

    def analyze(self, text: str) -> SentimentResult:

        if not isinstance(text, str):
            raise InvalidTextError("Input text must be a string.")

        if not text.strip():
            raise InvalidTextError("Input text cannot be empty or whitespace-only.")

        try:
            scores = self._analyzer.polarity_scores(text)

            compound = scores["compound"]

            return SentimentResult(
                label=self._thresholds.classify(compound),
                positive=scores["pos"],
                negative=scores["neg"],
                neutral=scores["neu"],
                compound=compound,
                engine=self.name,
            )

        except Exception as exc:
            raise SentimentEngineError("VADER sentiment analysis failed.") from exc
