"""Baseline sentiment classifiers."""

from collections import Counter
from collections.abc import Sequence

from sentimeter.models import SentimentLabel


class MajorityClassifier:
    def __init__(self) -> None:
        self._label: SentimentLabel | None = None

    @property
    def label(self) -> SentimentLabel:
        if self._label is None:
            raise RuntimeError("Classifier has not been fitted.")

        return self._label

    def fit(
        self,
        labels: Sequence[SentimentLabel],
    ) -> "MajorityClassifier":
        if not labels:
            raise ValueError("At least one label is required.")

        if any(not isinstance(label, SentimentLabel) for label in labels):
            raise ValueError("Invalid sentiment label.")

        counts = Counter(labels)

        self._label = sorted(
            counts,
            key=lambda label: (-counts[label], label.value),
        )[0]

        return self

    def predict(self, sample_count: int) -> list[SentimentLabel]:
        if type(sample_count) is not int or sample_count < 0:
            raise ValueError("Invalid sample count.")

        return [self.label] * sample_count
