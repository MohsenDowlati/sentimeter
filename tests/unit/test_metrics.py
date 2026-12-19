import pytest

from sentimeter.evaluation import evaluate_predictions
from sentimeter.models import SentimentLabel

P = SentimentLabel.POSITIVE
N = SentimentLabel.NEGATIVE
U = SentimentLabel.NEUTRAL


def test_perfect_classification():
    result = evaluate_predictions(
        [P, N, U],
        [P, N, U],
    )

    assert result["accuracy"] == 1.0
    assert result["macro_f1"] == 1.0
    assert result["weighted_f1"] == 1.0


def test_partial_classification():
    result = evaluate_predictions(
        [P, N, U],
        [P, N, P],
    )

    assert result["accuracy"] == pytest.approx(2 / 3)


def test_binary_ground_truth():
    result = evaluate_predictions(
        [P, N, P, N],
        [P, N, P, N],
    )

    assert result["macro_f1"] == 1.0

    assert result["macro_f1_all_classes"] == pytest.approx(2 / 3)


def test_neutral_prediction_is_binary_error():
    result = evaluate_predictions(
        [P, N],
        [U, N],
    )

    assert result["accuracy"] == 0.5


def test_confusion_matrix():
    result = evaluate_predictions(
        [N, N, U, P],
        [N, P, U, P],
    )

    assert result["confusion_matrix"]["values"] == [
        [1, 0, 1],
        [0, 1, 0],
        [0, 0, 1],
    ]


def test_empty_records():
    with pytest.raises(ValueError):
        evaluate_predictions([], [])


def test_mismatched_lengths():
    with pytest.raises(ValueError):
        evaluate_predictions([P], [P, N])


def test_invalid_labels():
    with pytest.raises(ValueError):
        evaluate_predictions(["unknown"], [P])
