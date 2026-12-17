from unittest.mock import MagicMock, patch

import pytest

from sentimeter import (
    DatabaseConnectionError,
    DatabaseError,
    InvalidConfigurationError,
    MissingDependencyError,
)
from sentimeter.integrations.mysql import (
    MySQLConfig,
    MySQLRepository,
    PostRecord,
)


@pytest.fixture
def repository() -> MySQLRepository:
    return MySQLRepository(
        MySQLConfig(
            database="sentimeter",
            user="sentimeter",
            password="test-password",
        )
    )


@pytest.fixture
def connector():
    module = MagicMock()

    class ConnectorError(Exception):
        """Simulated MySQL connector error."""

    module.Error = ConnectorError

    with patch(
        "sentimeter.integrations.mysql._require_dependency",
        return_value=module,
    ):
        yield module


def test_invalid_repository_config() -> None:
    with pytest.raises(InvalidConfigurationError):
        MySQLRepository(config={})


def test_missing_optional_dependency(
    repository,
) -> None:
    with (
        patch(
            "sentimeter.integrations.mysql.import_module",
            side_effect=ImportError("Missing connector"),
        ),
        pytest.raises(MissingDependencyError),
    ):
        repository.ping()


def test_connection_failure(
    repository,
    connector,
) -> None:
    connector.connect.side_effect = connector.Error("Connection refused")

    with pytest.raises(DatabaseConnectionError):
        repository.ping()


def test_transaction_commit(
    repository,
    connector,
) -> None:
    connection = connector.connect.return_value
    cursor = connection.cursor.return_value

    with repository.transaction() as active_cursor:
        assert active_cursor is cursor

    connection.commit.assert_called_once()
    connection.rollback.assert_not_called()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


def test_transaction_rollback(
    repository,
    connector,
) -> None:
    connection = connector.connect.return_value
    cursor = connection.cursor.return_value

    with pytest.raises(DatabaseError), repository.transaction():
        raise connector.Error("Query failed")

    connection.commit.assert_not_called()
    connection.rollback.assert_called_once()
    cursor.close.assert_called_once()
    connection.close.assert_called_once()


def test_unexpected_error_is_preserved(
    repository,
    connector,
) -> None:
    connection = connector.connect.return_value

    with pytest.raises(RuntimeError), repository.transaction():
        raise RuntimeError("Unexpected failure")

    connection.rollback.assert_called_once()
    connection.close.assert_called_once()


def test_commit_failure_rolls_back(
    repository,
    connector,
) -> None:
    connection = connector.connect.return_value

    connection.commit.side_effect = connector.Error("Commit failed")

    with pytest.raises(DatabaseError), repository.transaction():
        pass

    connection.rollback.assert_called_once()
    connection.close.assert_called_once()


def test_ping(
    repository,
    connector,
) -> None:
    connection = connector.connect.return_value
    cursor = connection.cursor.return_value

    cursor.fetchone.return_value = {"healthy": 1}

    assert repository.ping() is True


def test_empty_post_batch(repository) -> None:
    assert repository.insert_posts(1, []) == 0


def test_empty_result_batch(repository) -> None:
    assert repository.save_results([]) == 0


def test_invalid_post_batch(repository) -> None:
    with pytest.raises(ValueError):
        repository.insert_posts(
            1,
            ["invalid record"],
        )


def test_insert_posts_parameter_binding(
    repository,
    connector,
) -> None:
    cursor = connector.connect.return_value.cursor.return_value

    cursor.rowcount = 1

    text = "Example containing 'quotation marks'"

    posts = [
        PostRecord(
            source_record_key="001",
            raw_text=text,
        )
    ]

    assert repository.insert_posts(1, posts) == 1

    query, parameters = cursor.executemany.call_args.args

    assert text not in query
    assert parameters[0][3] == text


@pytest.mark.parametrize(
    ("limit", "after_id"),
    [
        (0, 0),
        (10001, 0),
        (True, 0),
        (100, -1),
    ],
)
def test_invalid_pagination(
    repository,
    limit,
    after_id,
) -> None:
    with pytest.raises(ValueError):
        repository.fetch_posts(
            1,
            limit=limit,
            after_id=after_id,
        )
