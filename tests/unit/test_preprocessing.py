from dataclasses import FrozenInstanceError, replace

import pytest

from sentimeter.exceptions import (
    InvalidConfigurationError,
    InvalidTextError,
)
from sentimeter.preprocessing import (
    PreprocessingConfig,
    TextPreprocessor,
)


@pytest.fixture
def preprocessor() -> TextPreprocessor:

    return TextPreprocessor()


def test_default_configuration() -> None:
    config = PreprocessingConfig()

    assert config.decode_html is True
    assert config.strip_html_tags is True
    assert config.normalize_unicode is True
    assert config.remove_urls is True
    assert config.remove_mentions is True
    assert config.normalize_hashtags is True
    assert config.normalize_whitespace is True


def test_default_preprocessor_configuration(
    preprocessor: TextPreprocessor,
) -> None:
    assert preprocessor.config == PreprocessingConfig()


def test_custom_configuration() -> None:
    config = PreprocessingConfig(remove_urls=False)
    preprocessor = TextPreprocessor(config)

    assert preprocessor.config is config


def test_configuration_is_immutable() -> None:
    config = PreprocessingConfig()

    with pytest.raises(FrozenInstanceError):
        config.remove_urls = False


@pytest.mark.parametrize(
    "field",
    [
        "decode_html",
        "strip_html_tags",
        "normalize_unicode",
        "remove_urls",
        "remove_mentions",
        "normalize_hashtags",
        "normalize_whitespace",
    ],
)
def test_invalid_configuration_values(field: str) -> None:
    with pytest.raises(InvalidConfigurationError):
        replace(
            PreprocessingConfig(),
            **{field: "invalid"},
        )


def test_invalid_configuration_object() -> None:
    with pytest.raises(InvalidConfigurationError):
        TextPreprocessor(config={})


@pytest.mark.parametrize(
    "value",
    [
        None,
        123,
        1.5,
        True,
        [],
        {},
        b"text",
    ],
)
def test_invalid_input_types(
    preprocessor: TextPreprocessor,
    value: object,
) -> None:
    with pytest.raises(InvalidTextError):
        preprocessor.preprocess(value)


@pytest.mark.parametrize(
    "text",
    [
        "",
        " ",
        "\n",
        "\t",
        "\r\n\t ",
    ],
)
def test_empty_inputs(
    preprocessor: TextPreprocessor,
    text: str,
) -> None:
    with pytest.raises(InvalidTextError):
        preprocessor.preprocess(text)


@pytest.mark.parametrize(
    "text",
    [
        "https://example.com",
        "@username",
        "<p></p>",
        "&nbsp;",
        "@username https://example.com",
    ],
)
def test_empty_after_preprocessing(
    preprocessor: TextPreprocessor,
    text: str,
) -> None:
    with pytest.raises(InvalidTextError):
        preprocessor.preprocess(text)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "Amazing https://example.com",
            "Amazing",
        ),
        (
            "Visit www.example.com today",
            "Visit today",
        ),
        (
            "Good HTTP://example.com",
            "Good",
        ),
        (
            "Love it https://example.com!",
            "Love it !",
        ),
        (
            "Bad https://example.com!!!",
            "Bad !!!",
        ),
        (
            "Good https://a.com and https://b.com",
            "Good and",
        ),
    ],
)
def test_url_removal(
    preprocessor: TextPreprocessor,
    text: str,
    expected: str,
) -> None:
    assert preprocessor.preprocess(text) == expected


def test_url_removal_disabled() -> None:
    preprocessor = TextPreprocessor(PreprocessingConfig(remove_urls=False))

    text = "Great https://example.com"

    assert preprocessor.preprocess(text) == text


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("@john Great work!", "Great work!"),
        ("Thanks @support", "Thanks"),
        ("@a @b Amazing", "Amazing"),
        ("Hello @user_123!", "Hello !"),
        ("Email user@example.com", "Email user@example.com"),
    ],
)
def test_mention_removal(
    preprocessor: TextPreprocessor,
    text: str,
    expected: str,
) -> None:
    assert preprocessor.preprocess(text) == expected


def test_mention_removal_disabled() -> None:
    preprocessor = TextPreprocessor(PreprocessingConfig(remove_mentions=False))

    text = "@john Great work!"

    assert preprocessor.preprocess(text) == text


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("#Amazing", "Amazing"),
        ("#terrible service", "terrible service"),
        ("I love #Python", "I love Python"),
        ("#good #excellent", "good excellent"),
        ("I use C#", "I use C#"),
    ],
)
def test_hashtag_normalization(
    preprocessor: TextPreprocessor,
    text: str,
    expected: str,
) -> None:
    assert preprocessor.preprocess(text) == expected


def test_hashtag_normalization_disabled() -> None:
    preprocessor = TextPreprocessor(PreprocessingConfig(normalize_hashtags=False))

    assert preprocessor.preprocess("#Amazing") == "#Amazing"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Good &amp; useful", "Good & useful"),
        ("I can&#39;t believe it!", "I can't believe it!"),
        ("&quot;Great&quot;", '"Great"'),
        ("Great&nbsp;product", "Great product"),
        ("2 &lt; 3", "2 < 3"),
    ],
)
def test_html_entity_decoding(
    preprocessor: TextPreprocessor,
    text: str,
    expected: str,
) -> None:
    assert preprocessor.preprocess(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("<p>Great product</p>", "Great product"),
        ("<b>Amazing!</b>", "Amazing!"),
        (
            '<div class="post">Bad service</div>',
            "Bad service",
        ),
        ("Great<br/>product", "Great product"),
        ("I love it <3", "I love it <3"),
        ("&lt;b&gt;Great&lt;/b&gt;", "Great"),
    ],
)
def test_html_tag_removal(
    preprocessor: TextPreprocessor,
    text: str,
    expected: str,
) -> None:
    assert preprocessor.preprocess(text) == expected


def test_html_decoding_disabled() -> None:
    preprocessor = TextPreprocessor(PreprocessingConfig(decode_html=False))

    text = "Great &amp; useful"

    assert preprocessor.preprocess(text) == text


def test_html_tag_removal_disabled() -> None:
    preprocessor = TextPreprocessor(PreprocessingConfig(strip_html_tags=False))

    text = "<b>Great</b>"

    assert preprocessor.preprocess(text) == text


def test_unicode_normalization(
    preprocessor: TextPreprocessor,
) -> None:
    text = "Cafe\u0301"

    assert preprocessor.preprocess(text) == "Café"


def test_unicode_normalization_disabled() -> None:
    preprocessor = TextPreprocessor(PreprocessingConfig(normalize_unicode=False))

    text = "Cafe\u0301"

    assert preprocessor.preprocess(text) == text


def test_non_ascii_text_preserved(
    preprocessor: TextPreprocessor,
) -> None:
    text = "Café naïve 日本語 سلام"

    assert preprocessor.preprocess(text) == text


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("  Great  product  ", "Great product"),
        ("Great\tproduct", "Great product"),
        ("Great\nproduct", "Great product"),
        ("Great\r\nproduct", "Great product"),
        ("Great \t\n product", "Great product"),
    ],
)
def test_whitespace_normalization(
    preprocessor: TextPreprocessor,
    text: str,
    expected: str,
) -> None:
    assert preprocessor.preprocess(text) == expected


def test_whitespace_normalization_disabled() -> None:
    preprocessor = TextPreprocessor(PreprocessingConfig(normalize_whitespace=False))

    text = "  Great   product  "

    assert preprocessor.preprocess(text) == text


@pytest.mark.parametrize(
    "text",
    [
        "I LOVE this product!",
        "This is terrible!!!",
        "Really good???",
        "I do not like this.",
        "I don't like it.",
        "This is AMAZING 😍",
        "I am disappointed 😢",
        "Happy :)",
        "Sad :(",
        "I love this <3",
        "Not bad at all!",
    ],
)
def test_sentiment_signals_preserved(
    preprocessor: TextPreprocessor,
    text: str,
) -> None:
    assert preprocessor.preprocess(text) == text


def test_complete_preprocessing_pipeline(
    preprocessor: TextPreprocessor,
) -> None:
    text = (
        "  @john <p>I REALLY love this!!! 😍 "
        "&amp; it's #Amazing "
        "https://example.com</p>\n"
    )

    expected = "I REALLY love this!!! 😍 & it's Amazing"

    assert preprocessor.preprocess(text) == expected


def test_original_text_is_not_modified(
    preprocessor: TextPreprocessor,
) -> None:
    text = "@john Great product!"
    original = text

    preprocessor.preprocess(text)

    assert text == original


def test_preprocessing_idempotency(
    preprocessor: TextPreprocessor,
) -> None:
    text = "@john Great &amp; #Amazing https://example.com"

    cleaned = preprocessor.preprocess(text)

    assert preprocessor.preprocess(cleaned) == cleaned


def test_all_processing_disabled() -> None:
    config = PreprocessingConfig(
        decode_html=False,
        strip_html_tags=False,
        normalize_unicode=False,
        remove_urls=False,
        remove_mentions=False,
        normalize_hashtags=False,
        normalize_whitespace=False,
    )

    preprocessor = TextPreprocessor(config)

    text = "  @john #Amazing &amp; https://example.com  "

    assert preprocessor.preprocess(text) == text
