"""Reusable sentiment classification metrics."""

from collections.abc import Sequence

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    recall_score,
)

from sentimeter.evaluation.models import EvaluationRecord
from sentimeter.models import SentimentLabel

LABELS = (
    SentimentLabel.NEGATIVE.value,
    SentimentLabel.NEUTRAL.value,
    SentimentLabel.POSITIVE.value,
)


def evaluate_predictions(
    ground_truth: Sequence[SentimentLabel],
    predictions: Sequence[SentimentLabel],
) -> dict:

    if not ground_truth:
        raise ValueError("Evaluation requires at least one record.")

    if len(ground_truth) != len(predictions):
        raise ValueError("Ground truth and predictions must have equal lengths.")

    if any(
        not isinstance(label, SentimentLabel) for label in (*ground_truth, *predictions)
    ):
        raise ValueError("All labels must be SentimentLabel instances.")

    y_true = [label.value for label in ground_truth]
    y_pred = [label.value for label in predictions]

    observed_labels = [label for label in LABELS if label in y_true]

    report = classification_report(
        y_true,
        y_pred,
        labels=list(LABELS),
        output_dict=True,
        zero_division=0,
    )

    matrix = confusion_matrix(
        y_true,
        y_pred,
        labels=list(LABELS),
    )

    return {
        "sample_count": len(y_true),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "balanced_accuracy": float(
            recall_score(
                y_true,
                y_pred,
                labels=observed_labels,
                average="macro",
                zero_division=0,
            )
        ),
        "macro_f1": float(
            f1_score(
                y_true,
                y_pred,
                labels=observed_labels,
                average="macro",
                zero_division=0,
            )
        ),
        "macro_f1_all_classes": float(
            f1_score(
                y_true,
                y_pred,
                labels=list(LABELS),
                average="macro",
                zero_division=0,
            )
        ),
        "weighted_f1": float(
            f1_score(
                y_true,
                y_pred,
                labels=list(LABELS),
                average="weighted",
                zero_division=0,
            )
        ),
        "per_class": {label: report[label] for label in LABELS},
        "observed_ground_truth_labels": observed_labels,
        "confusion_matrix": {
            "labels": list(LABELS),
            "values": matrix.tolist(),
        },
    }


def evaluate_records(
    records: Sequence[EvaluationRecord],
) -> dict:

    return evaluate_predictions(
        [record.ground_truth for record in records],
        [record.predicted_label for record in records],
    )
