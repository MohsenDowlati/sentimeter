"""Deterministic fingerprints for sentiment analysis configurations."""

import hashlib
import json
from dataclasses import asdict
from importlib.metadata import version

from sentimeter.analyzer import SentimentAnalyzer
from sentimeter.engines.vader import VaderEngine
from sentimeter.exceptions import InvalidConfigurationError


def build_config_hash(
    analyzer: SentimentAnalyzer,
) -> str:
    # SHA-256

    if not isinstance(analyzer, SentimentAnalyzer):
        raise InvalidConfigurationError(
            "Analyzer must be a SentimentAnalyzer instance."
        )

    if type(analyzer.engine) is not VaderEngine:
        raise InvalidConfigurationError(
            "Automatic configuration hashing currently "
            "supports the built-in VADER engine only."
        )

    configuration = {
        "fingerprint_version": 1,
        "engine": analyzer.engine.name,
        "engine_version": version("vaderSentiment"),
        "preprocessing": asdict(analyzer.preprocessor.config),
        "thresholds": asdict(analyzer.engine.thresholds),
    }

    serialized = json.dumps(
        configuration,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )

    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()
