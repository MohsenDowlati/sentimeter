"""VADER classification threshold experiments."""

from collections.abc import Sequence
from itertools import product

from sklearn.model_selection import train_test_split

from sentimeter.evaluation.metrics import evaluate_predictions
from sentimeter.evaluation.models import EvaluationRecord
from sentimeter.models import SentimentThresholds


def evaluate_thresholds(
    records: Sequence[EvaluationRecord],
    thresholds: SentimentThresholds,
) -> dict:
    ground_truth = [record.ground_truth for record in records]

    predictions = [thresholds.classify(record.compound_score) for record in records]

    return evaluate_predictions(
        ground_truth,
        predictions,
    )


def optimize_thresholds(
    records: Sequence[EvaluationRecord],
    *,
    negative_candidates: Sequence[float] = (
        -0.3,
        -0.2,
        -0.1,
        -0.05,
        -0.01,
    ),
    positive_candidates: Sequence[float] = (
        0.01,
        0.05,
        0.1,
        0.2,
        0.3,
    ),
    random_seed: int = 42,
) -> dict:

    if not records:
        raise ValueError("No evaluation records supplied.")

    calibration, holdout = train_test_split(
        list(records),
        test_size=0.2,
        random_state=random_seed,
        stratify=[record.ground_truth.value for record in records],
    )

    candidates = []

    for negative, positive in product(
        negative_candidates,
        positive_candidates,
    ):
        thresholds = SentimentThresholds(
            negative=negative,
            positive=positive,
        )

        metrics = evaluate_thresholds(
            calibration,
            thresholds,
        )

        candidates.append(
            {
                "negative": negative,
                "positive": positive,
                "macro_f1": metrics["macro_f1"],
                "accuracy": metrics["accuracy"],
            }
        )

    if not candidates:
        raise ValueError("No threshold candidates supplied.")

    candidates.sort(
        key=lambda item: (
            -item["macro_f1"],
            -item["accuracy"],
            abs(item["negative"] + 0.05) + abs(item["positive"] - 0.05),
            item["negative"],
            item["positive"],
        )
    )

    best = candidates[0]

    optimized = SentimentThresholds(
        negative=best["negative"],
        positive=best["positive"],
    )

    default_metrics = evaluate_thresholds(
        holdout,
        SentimentThresholds(),
    )

    optimized_metrics = evaluate_thresholds(
        holdout,
        optimized,
    )

    return {
        "random_seed": random_seed,
        "calibration_count": len(calibration),
        "holdout_count": len(holdout),
        "candidate_count": len(candidates),
        "best_thresholds": {
            "negative": optimized.negative,
            "positive": optimized.positive,
        },
        "candidates": candidates,
        "default_holdout_metrics": default_metrics,
        "optimized_holdout_metrics": optimized_metrics,
        "macro_f1_improvement": (
            optimized_metrics["macro_f1"] - default_metrics["macro_f1"]
        ),
    }
