"""Sentiment analysis performance benchmarks."""

from collections.abc import Sequence
from math import ceil
from statistics import median
from time import perf_counter_ns

from sentimeter import SentimentAnalyzer


def percentile(
    values: Sequence[float],
    percentage: float,
) -> float:
    if not values:
        raise ValueError("No benchmark measurements.")

    if not 0 < percentage <= 100:
        raise ValueError("Invalid percentile.")

    ordered = sorted(values)

    index = ceil(percentage / 100 * len(ordered)) - 1

    return ordered[index]


def benchmark_analyzer(
    texts: Sequence[str],
    analyzer: SentimentAnalyzer | None = None,
    *,
    repetitions: int = 3,
    warmup: int = 100,
) -> dict:

    if not texts:
        raise ValueError("Benchmark requires input texts.")

    if type(repetitions) is not int or repetitions <= 0:
        raise ValueError("Invalid repetition count.")

    if type(warmup) is not int or warmup < 0:
        raise ValueError("Invalid warmup count.")

    analyzer = analyzer if analyzer is not None else SentimentAnalyzer()

    for text in texts[:warmup]:
        analyzer.analyze(text)

    latencies = []
    durations = []

    for _ in range(repetitions):
        started = perf_counter_ns()

        for text in texts:
            item_started = perf_counter_ns()

            analyzer.analyze(text)

            elapsed = perf_counter_ns() - item_started

            latencies.append(elapsed / 1_000_000)

        durations.append((perf_counter_ns() - started) / 1_000_000_000)

    total_records = len(texts) * repetitions
    total_seconds = sum(durations)

    return {
        "sample_count": len(texts),
        "repetitions": repetitions,
        "total_records": total_records,
        "total_seconds": total_seconds,
        "throughput": total_records / total_seconds,
        "mean_latency_ms": sum(latencies) / len(latencies),
        "median_latency_ms": median(latencies),
        "p95_latency_ms": percentile(latencies, 95),
        "p99_latency_ms": percentile(latencies, 99),
        "max_latency_ms": max(latencies),
    }
