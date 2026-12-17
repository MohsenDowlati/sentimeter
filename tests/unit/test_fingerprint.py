import re
from unittest.mock import patch

import pytest

from sentimeter import (
    InvalidConfigurationError,
    PreprocessingConfig,
    SentimentAnalyzer,
    SentimentThresholds,
    build_config_hash,
)


def test_hash_format() -> None:
    analyzer = SentimentAnalyzer()

    config_hash = build_config_hash(analyzer)

    assert re.fullmatch(
        r"[0-9a-f]{64}",
        config_hash,
    )


def test_hash_is_deterministic() -> None:
    first = SentimentAnalyzer()
    second = SentimentAnalyzer()

    assert build_config_hash(first) == build_config_hash(second)


def test_threshold_changes_hash() -> None:
    default = SentimentAnalyzer()

    custom = SentimentAnalyzer(
        thresholds=SentimentThresholds(
            negative=-0.20,
            positive=0.20,
        )
    )

    assert build_config_hash(default) != build_config_hash(custom)


def test_preprocessing_changes_hash() -> None:
    default = SentimentAnalyzer()

    custom = SentimentAnalyzer(
        preprocessing_config=PreprocessingConfig(remove_urls=False)
    )

    assert build_config_hash(default) != build_config_hash(custom)


def test_engine_version_changes_hash() -> None:
    analyzer = SentimentAnalyzer()

    with patch(
        "sentimeter.fingerprint.version",
        return_value="1.0.0",
    ):
        first = build_config_hash(analyzer)

    with patch(
        "sentimeter.fingerprint.version",
        return_value="2.0.0",
    ):
        second = build_config_hash(analyzer)

    assert first != second


def test_invalid_analyzer_rejected() -> None:
    with pytest.raises(InvalidConfigurationError):
        build_config_hash(None)
