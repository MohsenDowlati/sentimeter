import pytest

from sentimeter.evaluation import MajorityClassifier
from sentimeter.models import SentimentLabel

P = SentimentLabel.POSITIVE
N = SentimentLabel.NEGATIVE


def test_majority_prediction():
    classifier = MajorityClassifier().fit([P, N, N, N])

    assert classifier.label == N
    assert classifier.predict(3) == [N, N, N]


def test_empty_fit():
    with pytest.raises(ValueError):
        MajorityClassifier().fit([])


def test_predict_before_fit():
    with pytest.raises(RuntimeError):
        MajorityClassifier().predict(1)


def test_deterministic_tie():
    classifier = MajorityClassifier().fit([P, N])

    assert classifier.label == N


def test_negative_sample_count():
    classifier = MajorityClassifier().fit([P])

    with pytest.raises(ValueError):
        classifier.predict(-1)
