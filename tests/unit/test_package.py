from importlib.metadata import version

import sentimeter


def test_package_import() -> None:
    assert sentimeter.__name__ == "sentimeter"


def test_package_version() -> None:
    assert sentimeter.__version__ == version("sentimeter")


def test_public_api() -> None:
    assert "__version__" in sentimeter.__all__


def test_core_models_are_public() -> None:

    assert hasattr(sentimeter, "SentimentLabel")
    assert hasattr(sentimeter, "SentimentThresholds")
    assert hasattr(sentimeter, "SentimentResult")


def test_engine_interface_is_public() -> None:

    assert hasattr(sentimeter, "SentimentEngine")


def test_exceptions_are_public() -> None:

    expected_exceptions = [
        "SentimeterError",
        "InvalidTextError",
        "InvalidConfigurationError",
        "SentimentEngineError",
    ]

    for name in expected_exceptions:
        assert hasattr(sentimeter, name)
        assert name in sentimeter.__all__


def test_preprocessing_api_is_public() -> None:

    assert hasattr(sentimeter, "PreprocessingConfig")
    assert hasattr(sentimeter, "TextPreprocessor")

    assert "PreprocessingConfig" in sentimeter.__all__
    assert "TextPreprocessor" in sentimeter.__all__


def test_analysis_api_is_public() -> None:

    assert hasattr(sentimeter, "SentimentAnalyzer")
    assert hasattr(sentimeter, "VaderEngine")

    assert "SentimentAnalyzer" in sentimeter.__all__
    assert "VaderEngine" in sentimeter.__all__
