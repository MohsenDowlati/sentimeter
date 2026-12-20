import os
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def pytest_addoption(parser):

    parser.addoption(
        "--run-integration",
        action="store_true",
        default=False,
        help="Enable MySQL integration tests.",
    )


def pytest_collection_modifyitems(config, items):
    if config.getoption("--run-integration"):
        return

    skip_integration = pytest.mark.skip(
        reason="Use --run-integration to enable MySQL tests."
    )

    for item in items:
        if "integration" in item.keywords:
            item.add_marker(skip_integration)


@pytest.fixture(scope="session")
def mysql_test_config():
    from sentimeter.integrations.mysql import MySQLConfig

    env_file = Path(
        os.environ.get(
            "SENTIMETER_TEST_ENV_FILE",
            str(PROJECT_ROOT / ".env.test"),
        )
    )

    if not env_file.is_file():
        pytest.fail(f"Test environment file not found: {env_file}")

    config = MySQLConfig.from_env(env_file)

    if config.database != "sentimeter_test":
        pytest.fail("Integration tests must use the sentimeter_test database.")

    if config.host not in ("127.0.0.1", "localhost"):
        pytest.fail("Integration tests require a local test database.")

    if config.port != 3307:
        pytest.fail("Integration tests must use port 3307.")

    return config


@pytest.fixture(scope="session")
def mysql_repository(mysql_test_config):

    from sentimeter.integrations.mysql import MySQLRepository

    repository = MySQLRepository(mysql_test_config)

    repository.ping()

    return repository
