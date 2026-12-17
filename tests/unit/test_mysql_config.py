from dataclasses import FrozenInstanceError, replace

import pytest

from sentimeter import (
    InvalidConfigurationError,
    SentimentLabel,
    SentimentResult,
)
from sentimeter.integrations.mysql import (
    AnalysisRecord,
    MySQLConfig,
    PostRecord,
)


@pytest.fixture
def config() -> MySQLConfig:
    return MySQLConfig(
        database="sentimeter",
        user="sentimeter",
        password="test-secret",
    )


@pytest.fixture
def result() -> SentimentResult:
    return SentimentResult(
        label=SentimentLabel.POSITIVE,
        positive=0.6,
        negative=0.1,
        neutral=0.3,
        compound=0.7,
        engine="vader",
    )


def test_default_configuration(config) -> None:
    assert config.host == "127.0.0.1"
    assert config.port == 3307
    assert config.connection_timeout == 10


def test_password_hidden_from_repr(config) -> None:
    assert "test-secret" not in repr(config)


def test_configuration_is_immutable(config) -> None:
    with pytest.raises(FrozenInstanceError):
        config.port = 3306


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("database", ""),
        ("user", ""),
        ("password", ""),
        ("host", ""),
        ("port", 0),
        ("port", 65536),
        ("port", True),
        ("port", "3307"),
        ("connection_timeout", 0),
        ("connection_timeout", -1),
    ],
)
def test_invalid_configuration(
    config,
    field,
    value,
) -> None:
    with pytest.raises(InvalidConfigurationError):
        replace(
            config,
            **{field: value},
        )


def test_configuration_from_environment(
    monkeypatch,
) -> None:
    monkeypatch.setenv(
        "MYSQL_DATABASE",
        "test_database",
    )

    monkeypatch.setenv(
        "MYSQL_USER",
        "test_user",
    )

    monkeypatch.setenv(
        "MYSQL_PASSWORD",
        "test_password",
    )

    monkeypatch.setenv(
        "MYSQL_HOST",
        "localhost",
    )

    monkeypatch.setenv(
        "MYSQL_PORT",
        "3308",
    )

    monkeypatch.setenv(
        "MYSQL_CONNECTION_TIMEOUT",
        "15",
    )

    config = MySQLConfig.from_env()

    assert config.database == "test_database"
    assert config.user == "test_user"
    assert config.host == "localhost"
    assert config.port == 3308
    assert config.connection_timeout == 15


def test_missing_environment_variable(
    monkeypatch,
) -> None:
    monkeypatch.delenv(
        "MYSQL_PASSWORD",
        raising=False,
    )

    with pytest.raises(
        InvalidConfigurationError,
        match="MYSQL_PASSWORD",
    ):
        MySQLConfig.from_env()


def test_invalid_environment_port(
    monkeypatch,
) -> None:
    monkeypatch.setenv("MYSQL_DATABASE", "test")
    monkeypatch.setenv("MYSQL_USER", "test")
    monkeypatch.setenv("MYSQL_PASSWORD", "test")
    monkeypatch.setenv("MYSQL_PORT", "invalid")

    with pytest.raises(InvalidConfigurationError):
        MySQLConfig.from_env()


def test_valid_post_record() -> None:
    post = PostRecord(
        source_record_key="001",
        raw_text="Amazing product!",
        entity="Sentimeter",
        original_label="Positive",
        ground_truth=SentimentLabel.POSITIVE,
    )

    assert post.source_record_key == "001"
    assert post.ground_truth is SentimentLabel.POSITIVE


def test_nullable_post_fields() -> None:
    post = PostRecord(
        source_record_key="001",
        raw_text="Example text",
    )

    assert post.entity is None
    assert post.original_label is None
    assert post.ground_truth is None


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("source_record_key", ""),
        ("source_record_key", "x" * 192),
        ("raw_text", ""),
        ("raw_text", "   "),
        ("raw_text", None),
        ("entity", "x" * 256),
        ("original_label", "x" * 51),
        ("ground_truth", "unknown"),
    ],
)
def test_invalid_post_record(
    field,
    value,
) -> None:
    post = PostRecord(
        source_record_key="001",
        raw_text="Example text",
    )

    with pytest.raises(ValueError):
        replace(
            post,
            **{field: value},
        )


def test_valid_analysis_record(result) -> None:
    record = AnalysisRecord(
        post_id=1,
        cleaned_text="Amazing product!",
        result=result,
        config_hash="a" * 64,
    )

    assert record.post_id == 1
    assert record.result is result


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("post_id", 0),
        ("post_id", -1),
        ("post_id", True),
        ("cleaned_text", ""),
        ("config_hash", "invalid"),
        ("config_hash", "g" * 64),
        ("config_hash", "A" * 64),
        ("library_version", ""),
        ("result", None),
    ],
)
def test_invalid_analysis_record(
    result,
    field,
    value,
) -> None:
    record = AnalysisRecord(
        post_id=1,
        cleaned_text="Amazing product!",
        result=result,
        config_hash="a" * 64,
    )

    with pytest.raises(ValueError):
        replace(
            record,
            **{field: value},
        )
