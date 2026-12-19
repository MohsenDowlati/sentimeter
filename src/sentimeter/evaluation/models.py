"""Data models for sentiment classification evaluation."""

from dataclasses import dataclass

from sentimeter.models import SentimentLabel


@dataclass(frozen=True, slots=True)
class EvaluationRecord:
    post_id: int
    ground_truth: SentimentLabel
    predicted_label: SentimentLabel
    compound_score: float
    entity: str | None = None

    def __post_init__(self) -> None:
        if type(self.post_id) is not int or self.post_id <= 0:
            raise ValueError("post_id must be a positive integer.")

        if not isinstance(self.ground_truth, SentimentLabel):
            raise ValueError("Invalid ground-truth label.")

        if not isinstance(self.predicted_label, SentimentLabel):
            raise ValueError("Invalid predicted label.")

        if not -1.0 <= self.compound_score <= 1.0:
            raise ValueError("Compound score must be between -1 and 1.")


@dataclass(frozen=True, slots=True)
class EvaluationCoverage:
    total_posts: int
    eligible_posts: int
    evaluated_posts: int

    def __post_init__(self) -> None:
        counts = (
            self.total_posts,
            self.eligible_posts,
            self.evaluated_posts,
        )

        if any(type(value) is not int for value in counts):
            raise ValueError("Coverage counts must be integers.")

        if not (0 <= self.evaluated_posts <= self.eligible_posts <= self.total_posts):
            raise ValueError("Invalid evaluation coverage counts.")

    @property
    def excluded_posts(self) -> int:
        return self.total_posts - self.eligible_posts

    @property
    def missing_predictions(self) -> int:
        return self.eligible_posts - self.evaluated_posts

    @property
    def coverage(self) -> float:
        if self.eligible_posts == 0:
            return 0.0

        return self.evaluated_posts / self.eligible_posts

    def to_dict(self) -> dict:
        return {
            "total_posts": self.total_posts,
            "eligible_posts": self.eligible_posts,
            "evaluated_posts": self.evaluated_posts,
            "excluded_posts": self.excluded_posts,
            "missing_predictions": self.missing_predictions,
            "coverage": self.coverage,
        }
