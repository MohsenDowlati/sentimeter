"""Core data models used throughout the Sentimeter library."""

from dataclasses import dataclass
from enum import StrEnum
from math import isfinite

from sentimeter.exceptions import InvalidConfigurationError


class SentimentLabel(StrEnum):
    """Supported sentiment classification labels."""

    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


def _is_valid_score(
    value: float,
    minimum: float,
    maximum: float,
) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and minimum <= value <= maximum
        and isfinite(value)
    )


@dataclass(frozen=True, slots=True)
class SentimentThresholds:
    negative: float = -0.05
    positive: float = 0.05

    def __post_init__(self) -> None:

        if not _is_valid_score(self.negative, -1.0, 0.0):
            raise InvalidConfigurationError(
                "Negative threshold must be between -1 and 0."
            )

        if not _is_valid_score(self.positive, 0.0, 1.0):
            raise InvalidConfigurationError(
                "Positive threshold must be between 0 and 1."
            )

        if self.negative >= self.positive:
            raise InvalidConfigurationError(
                "Negative threshold must be less than positive threshold."
            )

    def classify(self, compound: float) -> SentimentLabel:
        if not _is_valid_score(compound, -1.0, 1.0):
            raise ValueError("Compound score must be between -1 and 1.")

        if compound >= self.positive:
            return SentimentLabel.POSITIVE

        if compound <= self.negative:
            return SentimentLabel.NEGATIVE

        return SentimentLabel.NEUTRAL


@dataclass(frozen=True, slots=True)
class SentimentResult:
    label: SentimentLabel
    positive: float
    negative: float
    neutral: float
    compound: float
    engine: str

    def __post_init__(self) -> None:
        if not isinstance(self.label, SentimentLabel):
            raise ValueError("Label must be a SentimentLabel instance.")

        scores = {
            "positive": self.positive,
            "negative": self.negative,
            "neutral": self.neutral,
        }

        for name, score in scores.items():
            if not _is_valid_score(score, 0.0, 1.0):
                raise ValueError(f"{name} score must be between 0 and 1.")

        if not _is_valid_score(self.compound, -1.0, 1.0):
            raise ValueError("Compound score must be between -1 and 1.")

        if not isinstance(self.engine, str) or not self.engine.strip():
            raise ValueError("Engine name must be a non-empty string.")

    def to_dict(self) -> dict[str, str | float]:
        return {
            "label": self.label.value,
            "positive": self.positive,
            "negative": self.negative,
            "neutral": self.neutral,
            "compound": self.compound,
            "engine": self.engine,
        }
