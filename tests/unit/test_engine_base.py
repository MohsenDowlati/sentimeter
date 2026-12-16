import pytest

from sentimeter.engines.base import SentimentEngine
from sentimeter.models import SentimentLabel, SentimentResult


class DummyEngine(SentimentEngine):
    @property
    def name(self) -> str:
        return "dummy"

    def analyze(self, text: str) -> SentimentResult:
        return SentimentResult(
            label=SentimentLabel.NEUTRAL,
            positive=0.0,
            negative=0.0,
            neutral=1.0,
            compound=0.0,
            engine=self.name,
        )


class IncompleteEngine(SentimentEngine):
    @property
    def name(self) -> str:

        return "incomplete"


def test_abstract_engine_cannot_be_instantiated() -> None:

    with pytest.raises(TypeError):
        SentimentEngine()


def test_incomplete_engine_cannot_be_instantiated() -> None:

    with pytest.raises(TypeError):
        IncompleteEngine()


def test_concrete_engine_can_be_instantiated() -> None:

    engine = DummyEngine()

    assert isinstance(engine, SentimentEngine)


def test_engine_name() -> None:

    engine = DummyEngine()

    assert engine.name == "dummy"


def test_engine_analysis_contract() -> None:

    engine = DummyEngine()

    result = engine.analyze("Example text")

    assert isinstance(result, SentimentResult)
    assert result.label is SentimentLabel.NEUTRAL
    assert result.compound == 0.0
    assert result.engine == engine.name
