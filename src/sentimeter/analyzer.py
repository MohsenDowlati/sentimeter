from collections.abc import Iterable, Iterator

from sentimeter.engines.base import SentimentEngine
from sentimeter.engines.vader import VaderEngine
from sentimeter.exceptions import (
    InvalidConfigurationError,
    InvalidTextError,
    SentimentEngineError,
    SentimeterError,
)
from sentimeter.models import SentimentResult, SentimentThresholds
from sentimeter.preprocessing import (
    PreprocessingConfig,
    TextPreprocessor,
)


class SentimentAnalyzer:
    def __init__(
        self,
        *,
        engine: SentimentEngine | None = None,
        preprocessing_config: PreprocessingConfig | None = None,
        thresholds: SentimentThresholds | None = None,
    ) -> None:

        if engine is not None and not isinstance(engine, SentimentEngine):
            raise InvalidConfigurationError(
                "Engine must implement the SentimentEngine interface."
            )

        if engine is not None and thresholds is not None:
            raise InvalidConfigurationError(
                "Configure thresholds directly on the custom engine."
            )

        self._preprocessor = TextPreprocessor(config=preprocessing_config)

        self._engine = (
            engine if engine is not None else VaderEngine(thresholds=thresholds)
        )

    @property
    def engine(self) -> SentimentEngine:

        return self._engine

    @property
    def preprocessor(self) -> TextPreprocessor:

        return self._preprocessor

    def analyze(self, text: str) -> SentimentResult:

        cleaned_text = self._preprocessor.preprocess(text)

        try:
            result = self._engine.analyze(cleaned_text)

        except SentimeterError:
            raise

        except Exception as exc:
            raise SentimentEngineError(
                "The sentiment engine failed to analyze text."
            ) from exc

        if not isinstance(result, SentimentResult):
            raise SentimentEngineError(
                "The sentiment engine returned an invalid result."
            )

        return result

    def iter_analyze(
        self,
        texts: Iterable[str],
    ) -> Iterator[SentimentResult]:

        if isinstance(texts, (str, bytes)):
            raise InvalidTextError(
                "Batch input must be an iterable of strings, not a single string."
            )

        try:
            iterator = iter(texts)
        except TypeError as exc:
            raise InvalidTextError("Batch input must be iterable.") from exc

        for text in iterator:
            yield self.analyze(text)

    def analyze_batch(
        self,
        texts: Iterable[str],
    ) -> list[SentimentResult]:

        return list(self.iter_analyze(texts))
