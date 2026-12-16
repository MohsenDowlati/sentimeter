from importlib.metadata import version

import sentimeter


def test_package_import() -> None:
    assert sentimeter.__name__ == "sentimeter"


def test_package_version() -> None:
    assert sentimeter.__version__ == version("sentimeter")


def test_public_api() -> None:
    assert "__version__" in sentimeter.__all__


def test_core_models_are_public() -> None:
    """Verify that core models are exposed by the public API."""

    assert hasattr(sentimeter, "SentimentLabel")
    assert hasattr(sentimeter, "SentimentThresholds")
    assert hasattr(sentimeter, "SentimentResult")


def test_engine_interface_is_public() -> None:
    """Verify that the engine interface is publicly accessible."""

    assert hasattr(sentimeter, "SentimentEngine")


def test_exceptions_are_public() -> None:
    """Verify that library exceptions are publicly accessible."""

    expected_exceptions = [
        "SentimeterError",
        "InvalidTextError",
        "InvalidConfigurationError",
        "SentimentEngineError",
    ]

    for name in expected_exceptions:
        assert hasattr(sentimeter, name)
        assert name in sentimeter.__all__
