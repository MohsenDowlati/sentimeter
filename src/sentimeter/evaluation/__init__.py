"""Sentimeter sentiment evaluation API."""

from sentimeter.evaluation.baseline import MajorityClassifier
from sentimeter.evaluation.metrics import (
    evaluate_predictions,
    evaluate_records,
)
from sentimeter.evaluation.models import (
    EvaluationCoverage,
    EvaluationRecord,
)

__all__ = [
    "EvaluationCoverage",
    "EvaluationRecord",
    "MajorityClassifier",
    "evaluate_predictions",
    "evaluate_records",
]
