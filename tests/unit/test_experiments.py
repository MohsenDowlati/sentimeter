from sentimeter.evaluation.experiments import (
    evaluate_thresholds,
    optimize_thresholds,
)
from sentimeter.evaluation.models import EvaluationRecord
from sentimeter.models import (
    SentimentLabel,
    SentimentThresholds,
)


def make_records():
    records = []

    examples = [
        (SentimentLabel.POSITIVE, 0.8),
        (SentimentLabel.NEGATIVE, -0.8),
        (SentimentLabel.NEUTRAL, 0.0),
    ]

    for index in range(90):
        label, score = examples[index % 3]

        records.append(
            EvaluationRecord(
                post_id=index + 1,
                ground_truth=label,
                predicted_label=label,
                compound_score=score,
            )
        )

    return records


def test_threshold_evaluation():
    result = evaluate_thresholds(
        make_records(),
        SentimentThresholds(),
    )

    assert result["accuracy"] == 1.0


def test_threshold_grid():
    result = optimize_thresholds(make_records())

    assert result["candidate_count"] == 25
    assert result["calibration_count"] == 72
    assert result["holdout_count"] == 18


def test_reproducibility():
    records = make_records()

    first = optimize_thresholds(records)
    second = optimize_thresholds(records)

    assert first == second
