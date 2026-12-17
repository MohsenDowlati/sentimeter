"""Sentimeter: a modular sentiment analysis library."""

from importlib.metadata import version

from sentimeter.analyzer import SentimentAnalyzer
from sentimeter.engines.base import SentimentEngine
from sentimeter.engines.vader import VaderEngine
from sentimeter.exceptions import (
    DatabaseConnectionError,
    DatabaseError,
    InvalidConfigurationError,
    InvalidTextError,
    MissingDependencyError,
    SentimentEngineError,
    SentimeterError,
)
from sentimeter.fingerprint import build_config_hash
from sentimeter.models import (
    SentimentLabel,
    SentimentResult,
    SentimentThresholds,
)
from sentimeter.preprocessing import (
    PreprocessingConfig,
    TextPreprocessor,
)

__version__ = version("sentimeter")

__all__ = [
    "DatabaseConnectionError",
    "DatabaseError",
    "InvalidConfigurationError",
    "InvalidTextError",
    "MissingDependencyError",
    "PreprocessingConfig",
    "SentimentAnalyzer",
    "SentimentEngine",
    "SentimentEngineError",
    "SentimentLabel",
    "SentimentResult",
    "SentimentThresholds",
    "SentimeterError",
    "TextPreprocessor",
    "VaderEngine",
    "__version__",
    "build_config_hash",
]
