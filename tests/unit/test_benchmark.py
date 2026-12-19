import pytest

from sentimeter.evaluation.benchmark import (
    benchmark_analyzer,
    percentile,
)


def test_percentile():
    assert percentile([1, 2, 3, 4, 5], 95) == 5


def test_empty_percentile():
    with pytest.raises(ValueError):
        percentile([], 95)


def test_benchmark():
    result = benchmark_analyzer(
        [
            "Excellent product!",
            "Terrible service.",
            "The table is wooden.",
        ],
        repetitions=2,
        warmup=1,
    )

    assert result["total_records"] == 6
    assert result["throughput"] > 0
    assert result["p95_latency_ms"] >= 0


def test_empty_benchmark():
    with pytest.raises(ValueError):
        benchmark_analyzer([])
