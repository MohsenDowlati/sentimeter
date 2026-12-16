from importlib.metadata import version

import sentimeter


def test_package_import() -> None:
    assert sentimeter.__name__ == "sentimeter"


def test_package_version() -> None:
    assert sentimeter.__version__ == version("sentimeter")


def test_public_api() -> None:
    assert "__version__" in sentimeter.__all__
