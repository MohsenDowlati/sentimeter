import pytest

from sentimeter.exceptions import (
    InvalidConfigurationError,
    InvalidTextError,
    SentimentEngineError,
    SentimeterError,
)


@pytest.mark.parametrize(
    "exception_class",
    [
        InvalidTextError,
        InvalidConfigurationError,
        SentimentEngineError,
    ],
)
def test_exception_inheritance(
    exception_class: type[SentimeterError],
) -> None:
    assert issubclass(exception_class, SentimeterError)


@pytest.mark.parametrize(
    "exception_class",
    [
        InvalidTextError,
        InvalidConfigurationError,
        SentimentEngineError,
    ],
)
def test_base_exception_catches_subclasses(
    exception_class: type[SentimeterError],
) -> None:
    with pytest.raises(SentimeterError):
        raise exception_class("Test error")


def test_exception_message() -> None:
    error = InvalidTextError("Text cannot be empty.")

    assert str(error) == "Text cannot be empty."
