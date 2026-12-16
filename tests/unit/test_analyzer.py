import pytest

from sentimeter import (
    InvalidConfigurationError,
    InvalidTextError,
    PreprocessingConfig,
    SentimentAnalyzer,
    SentimentEngine,
    SentimentEngineError,
    SentimentLabel,
    SentimentResult,
    SentimentThresholds,
    TextPreprocessor,
    VaderEngine,
)


class RecordingEngine(SentimentEngine):
    def __init__(self) -> None:
        self.received: list[str] = []

    @property
    def name(self) -> str:
        return "recording"

    def analyze(self, text: str) -> SentimentResult:
        self.received.append(text)

        return SentimentResult(
            label=SentimentLabel.NEUTRAL,
            positive=0.0,
            negative=0.0,
            neutral=1.0,
            compound=0.0,
            engine=self.name,
        )


class FailingEngine(RecordingEngine):
    def analyze(self, text: str) -> SentimentResult:
        raise RuntimeError("Unexpected engine failure")


class LibraryErrorEngine(RecordingEngine):
    def analyze(self, text: str) -> SentimentResult:
        raise SentimentEngineError("Engine unavailable")


class InvalidResultEngine(RecordingEngine):
    def analyze(self, text: str) -> SentimentResult:
        return None


@pytest.fixture
def recording_engine() -> RecordingEngine:
    return RecordingEngine()


@pytest.fixture
def analyzer(
    recording_engine: RecordingEngine,
) -> SentimentAnalyzer:
    return SentimentAnalyzer(engine=recording_engine)


def test_default_engine() -> None:
    analyzer = SentimentAnalyzer()

    assert isinstance(analyzer.engine, VaderEngine)


def test_default_preprocessor(
    analyzer: SentimentAnalyzer,
) -> None:
    assert isinstance(
        analyzer.preprocessor,
        TextPreprocessor,
    )


def test_custom_engine(
    analyzer: SentimentAnalyzer,
    recording_engine: RecordingEngine,
) -> None:
    assert analyzer.engine is recording_engine


def test_invalid_engine() -> None:
    with pytest.raises(InvalidConfigurationError):
        SentimentAnalyzer(engine="vader")


def test_custom_engine_with_thresholds_rejected(
    recording_engine: RecordingEngine,
) -> None:
    with pytest.raises(InvalidConfigurationError):
        SentimentAnalyzer(
            engine=recording_engine,
            thresholds=SentimentThresholds(),
        )


def test_custom_thresholds() -> None:
    thresholds = SentimentThresholds(
        negative=-0.25,
        positive=0.25,
    )

    analyzer = SentimentAnalyzer(thresholds=thresholds)

    assert isinstance(analyzer.engine, VaderEngine)
    assert analyzer.engine.thresholds is thresholds


def test_preprocessing_before_analysis(
    analyzer: SentimentAnalyzer,
    recording_engine: RecordingEngine,
) -> None:
    analyzer.analyze("@mohsen Great product! https://example.com")

    assert recording_engine.received == ["Great product!"]


def test_custom_preprocessing(
    recording_engine: RecordingEngine,
) -> None:
    config = PreprocessingConfig(
        remove_mentions=False,
        remove_urls=False,
    )

    analyzer = SentimentAnalyzer(
        engine=recording_engine,
        preprocessing_config=config,
    )

    text = "@mohsen Great product! https://example.com"

    analyzer.analyze(text)

    assert recording_engine.received == [text]


def test_single_analysis(
    analyzer: SentimentAnalyzer,
) -> None:
    result = analyzer.analyze("Example text")

    assert isinstance(result, SentimentResult)
    assert result.engine == "recording"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Amazing product!", SentimentLabel.POSITIVE),
        ("Terrible service!", SentimentLabel.NEGATIVE),
        ("The table is wooden.", SentimentLabel.NEUTRAL),
    ],
)
def test_end_to_end_analysis(
    text: str,
    expected: SentimentLabel,
) -> None:
    analyzer = SentimentAnalyzer()

    assert analyzer.analyze(text).label is expected


def test_batch_analysis(
    analyzer: SentimentAnalyzer,
    recording_engine: RecordingEngine,
) -> None:
    texts = [
        "First post",
        "Second post",
        "Third post",
    ]

    results = analyzer.analyze_batch(texts)

    assert len(results) == 3
    assert recording_engine.received == texts

    assert all(isinstance(result, SentimentResult) for result in results)


def test_empty_batch(
    analyzer: SentimentAnalyzer,
) -> None:
    assert analyzer.analyze_batch([]) == []


def test_generator_batch(
    analyzer: SentimentAnalyzer,
) -> None:
    texts = (f"Post {index}" for index in range(5))

    results = analyzer.analyze_batch(texts)

    assert len(results) == 5


def test_tuple_batch(
    analyzer: SentimentAnalyzer,
) -> None:
    results = analyzer.analyze_batch(("First", "Second"))

    assert len(results) == 2


def test_lazy_analysis(
    analyzer: SentimentAnalyzer,
    recording_engine: RecordingEngine,
) -> None:
    iterator = analyzer.iter_analyze(["First", "Second", "Third"])

    assert recording_engine.received == []

    first = next(iterator)

    assert isinstance(first, SentimentResult)
    assert recording_engine.received == ["First"]

    next(iterator)

    assert recording_engine.received == [
        "First",
        "Second",
    ]

    remaining = list(iterator)

    assert len(remaining) == 1
    assert recording_engine.received == [
        "First",
        "Second",
        "Third",
    ]


@pytest.mark.parametrize(
    "texts",
    [
        "Single string",
        b"Bytes",
        None,
        123,
        True,
    ],
)
def test_invalid_batch_input(
    analyzer: SentimentAnalyzer,
    texts: object,
) -> None:
    with pytest.raises(InvalidTextError):
        analyzer.analyze_batch(texts)


def test_invalid_batch_item(
    analyzer: SentimentAnalyzer,
    recording_engine: RecordingEngine,
) -> None:
    with pytest.raises(InvalidTextError):
        analyzer.analyze_batch(
            [
                "Valid text",
                "",
                "Another valid text",
            ]
        )

    assert recording_engine.received == ["Valid text"]


@pytest.mark.parametrize(
    "text",
    [
        None,
        "",
        " ",
        123,
        "@username",
        "https://example.com",
    ],
)
def test_invalid_single_input(
    analyzer: SentimentAnalyzer,
    text: object,
) -> None:
    with pytest.raises(InvalidTextError):
        analyzer.analyze(text)


def test_preprocessing_failure_does_not_call_engine(
    analyzer: SentimentAnalyzer,
    recording_engine: RecordingEngine,
) -> None:
    with pytest.raises(InvalidTextError):
        analyzer.analyze("@username")

    assert recording_engine.received == []


def test_unexpected_engine_failure() -> None:
    analyzer = SentimentAnalyzer(engine=FailingEngine())

    with pytest.raises(SentimentEngineError) as exc_info:
        analyzer.analyze("Example text")

    assert isinstance(
        exc_info.value.__cause__,
        RuntimeError,
    )


def test_library_error_is_preserved() -> None:
    analyzer = SentimentAnalyzer(engine=LibraryErrorEngine())

    with pytest.raises(
        SentimentEngineError,
        match="Engine unavailable",
    ):
        analyzer.analyze("Example text")


def test_invalid_engine_result() -> None:
    analyzer = SentimentAnalyzer(engine=InvalidResultEngine())

    with pytest.raises(
        SentimentEngineError,
        match="invalid result",
    ):
        analyzer.analyze("Example text")
