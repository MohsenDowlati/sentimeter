"""Optional MySQL persistence integration for Sentimeter."""

import os
import re
from collections.abc import Iterator, Sequence
from contextlib import contextmanager, suppress
from dataclasses import dataclass, field
from importlib import import_module
from importlib.metadata import version
from pathlib import Path
from types import ModuleType

from sentimeter.exceptions import (
    DatabaseConnectionError,
    DatabaseError,
    InvalidConfigurationError,
    MissingDependencyError,
)
from sentimeter.models import SentimentLabel, SentimentResult

_HASH_PATTERN = re.compile(r"[0-9a-f]{64}")


def _require_dependency(name: str) -> ModuleType:
    try:
        return import_module(name)
    except ImportError as exc:
        raise MissingDependencyError(
            "MySQL integration requires the optional "
            "'mysql' dependencies. Install sentimeter[mysql]."
        ) from exc


def _validate_id(value: int, name: str) -> None:

    if type(value) is not int or value <= 0:
        raise ValueError(f"{name} must be a positive integer.")


def _validate_text(
    value: str,
    name: str,
    max_length: int | None = None,
) -> None:

    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string.")

    if max_length is not None and len(value) > max_length:
        raise ValueError(f"{name} must not exceed {max_length} characters.")


def _validate_optional_text(
    value: str | None,
    name: str,
    max_length: int,
) -> None:

    if value is not None:
        _validate_text(value, name, max_length)


def _validate_hash(config_hash: str) -> None:

    if not isinstance(config_hash, str) or _HASH_PATTERN.fullmatch(config_hash) is None:
        raise ValueError(
            "config_hash must contain 64 lowercase hexadecimal characters."
        )


@dataclass(frozen=True, slots=True)
class MySQLConfig:
    database: str
    user: str
    password: str = field(repr=False)

    host: str = "127.0.0.1"
    port: int = 3307
    connection_timeout: int = 10

    def __post_init__(self) -> None:

        for name in (
            "database",
            "user",
            "password",
            "host",
        ):
            value = getattr(self, name)

            if not isinstance(value, str) or not value.strip():
                raise InvalidConfigurationError(f"{name} must be a non-empty string.")

        if type(self.port) is not int or not 1 <= self.port <= 65535:
            raise InvalidConfigurationError("Port must be between 1 and 65535.")

        if type(self.connection_timeout) is not int or self.connection_timeout <= 0:
            raise InvalidConfigurationError(
                "Connection timeout must be a positive integer."
            )

    @classmethod
    def from_env(
        cls,
        env_file: str | Path | None = None,
    ) -> "MySQLConfig":

        if env_file is not None:
            dotenv = _require_dependency("dotenv")
            dotenv.load_dotenv(
                dotenv_path=env_file,
                override=False,
            )

        required = (
            "MYSQL_DATABASE",
            "MYSQL_USER",
            "MYSQL_PASSWORD",
        )

        missing = [name for name in required if not os.getenv(name)]

        if missing:
            raise InvalidConfigurationError(
                "Missing environment variables: " + ", ".join(missing)
            )

        try:
            port = int(os.getenv("MYSQL_PORT", "3307"))

            timeout = int(
                os.getenv(
                    "MYSQL_CONNECTION_TIMEOUT",
                    "10",
                )
            )

        except ValueError as exc:
            raise InvalidConfigurationError(
                "Database port and timeout must be integers."
            ) from exc

        return cls(
            database=os.environ["MYSQL_DATABASE"],
            user=os.environ["MYSQL_USER"],
            password=os.environ["MYSQL_PASSWORD"],
            host=os.getenv(
                "MYSQL_HOST",
                "127.0.0.1",
            ),
            port=port,
            connection_timeout=timeout,
        )


@dataclass(frozen=True, slots=True)
class PostRecord:
    source_record_key: str
    raw_text: str

    entity: str | None = None
    original_label: str | None = None
    ground_truth: SentimentLabel | None = None

    def __post_init__(self) -> None:
        _validate_text(
            self.source_record_key,
            "source_record_key",
            191,
        )

        _validate_text(
            self.raw_text,
            "raw_text",
        )

        _validate_optional_text(
            self.entity,
            "entity",
            255,
        )

        _validate_optional_text(
            self.original_label,
            "original_label",
            50,
        )

        if self.ground_truth is not None and not isinstance(
            self.ground_truth,
            SentimentLabel,
        ):
            raise ValueError("ground_truth must be a SentimentLabel or None.")


@dataclass(frozen=True, slots=True)
class StoredPost:
    id: int
    dataset_id: int
    source_record_key: str
    raw_text: str
    entity: str | None
    original_label: str | None
    ground_truth: SentimentLabel | None


@dataclass(frozen=True, slots=True)
class AnalysisRecord:
    post_id: int
    cleaned_text: str
    result: SentimentResult
    config_hash: str

    library_version: str = field(default_factory=lambda: version("sentimeter"))

    def __post_init__(self) -> None:
        _validate_id(
            self.post_id,
            "post_id",
        )

        _validate_text(
            self.cleaned_text,
            "cleaned_text",
        )

        _validate_text(
            self.library_version,
            "library_version",
            32,
        )

        _validate_hash(self.config_hash)

        if not isinstance(
            self.result,
            SentimentResult,
        ):
            raise ValueError("result must be a SentimentResult instance.")

        _validate_text(
            self.result.engine,
            "engine",
            50,
        )


_INSERT_POST_SQL = """
    INSERT INTO posts (
        dataset_id,
        source_record_key,
        entity,
        raw_text,
        original_label,
        ground_truth
    )
    VALUES (%s, %s, %s, %s, %s, %s)
    ON DUPLICATE KEY UPDATE
    source_record_key = source_record_key
"""


_INSERT_RESULT_SQL = """
    INSERT INTO sentiment_results (
        post_id,
        engine,
        library_version,
        config_hash,
        cleaned_text,
        predicted_label,
        positive_score,
        negative_score,
        neutral_score,
        compound_score
    )
    VALUES (
        %s, %s, %s, %s, %s,
        %s, %s, %s, %s, %s
    )
    ON DUPLICATE KEY UPDATE
        post_id = sentiment_results.post_id
"""


class MySQLRepository:
    def __init__(
        self,
        config: MySQLConfig,
    ) -> None:

        if not isinstance(config, MySQLConfig):
            raise InvalidConfigurationError("Config must be a MySQLConfig instance.")

        self._config = config

    @property
    def config(self) -> MySQLConfig:

        return self._config

    def _connect(self):

        connector = _require_dependency("mysql.connector")

        try:
            return connector.connect(
                host=self._config.host,
                port=self._config.port,
                database=self._config.database,
                user=self._config.user,
                password=self._config.password,
                connection_timeout=(self._config.connection_timeout),
                charset="utf8mb4",
                time_zone="+00:00",
                autocommit=False,
            )

        except connector.Error as exc:
            raise DatabaseConnectionError("Failed to connect to MySQL.") from exc

    @contextmanager
    def transaction(self) -> Iterator:

        connector = _require_dependency("mysql.connector")

        connection = self._connect()
        cursor = None

        try:
            cursor = connection.cursor(
                buffered=True,
                dictionary=True,
            )

            yield cursor

            connection.commit()

        except BaseException as exc:
            with suppress(connector.Error):
                connection.rollback()

            if isinstance(exc, connector.Error):
                raise DatabaseError("MySQL operation failed.") from exc

            raise

        finally:
            try:
                if cursor is not None:
                    with suppress(connector.Error):
                        cursor.close()
            finally:
                with suppress(connector.Error):
                    connection.close()

    def ping(self) -> bool:
        with self.transaction() as cursor:
            cursor.execute("SELECT 1 AS healthy")
            row = cursor.fetchone()
            return bool(row and row["healthy"] == 1)

    def get_or_create_dataset(
        self,
        name: str,
        source_url: str,
        description: str | None = None,
    ) -> int:

        _validate_text(
            name,
            "name",
            150,
        )

        _validate_text(
            source_url,
            "source_url",
            2048,
        )

        with self.transaction() as cursor:
            cursor.execute(
                """
                INSERT INTO datasets (
                    name,
                    source_url,
                    description
                )
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    id = LAST_INSERT_ID(id)
                """,
                (
                    name,
                    source_url,
                    description,
                ),
            )

            cursor.execute("SELECT LAST_INSERT_ID() AS id")

            return int(cursor.fetchone()["id"])

    def insert_posts(
        self,
        dataset_id: int,
        posts: Sequence[PostRecord],
    ) -> int:

        _validate_id(
            dataset_id,
            "dataset_id",
        )

        if not posts:
            return 0

        parameters = []

        for post in posts:
            if not isinstance(post, PostRecord):
                raise ValueError("All posts must be PostRecord instances.")

            parameters.append(
                (
                    dataset_id,
                    post.source_record_key,
                    post.entity,
                    post.raw_text,
                    post.original_label,
                    (
                        post.ground_truth.value
                        if post.ground_truth is not None
                        else None
                    ),
                )
            )

        with self.transaction() as cursor:
            cursor.executemany(
                _INSERT_POST_SQL,
                parameters,
            )

            count = cursor.rowcount
            return int(count) if count is not None and count >= 0 else len(parameters)

    @staticmethod
    def _parse_post(row: dict) -> StoredPost:
        label = row["ground_truth"]

        return StoredPost(
            id=row["id"],
            dataset_id=row["dataset_id"],
            source_record_key=row["source_record_key"],
            raw_text=row["raw_text"],
            entity=row["entity"],
            original_label=row["original_label"],
            ground_truth=(SentimentLabel(label) if label is not None else None),
        )

    @staticmethod
    def _validate_pagination(
        limit: int,
        after_id: int,
    ) -> None:
        if type(limit) is not int or not 1 <= limit <= 10000:
            raise ValueError("limit must be between 1 and 10000.")

        if type(after_id) is not int or after_id < 0:
            raise ValueError("after_id must be a non-negative integer.")

    def fetch_posts(
        self,
        dataset_id: int,
        *,
        limit: int = 1000,
        after_id: int = 0,
    ) -> list[StoredPost]:
        _validate_id(
            dataset_id,
            "dataset_id",
        )

        self._validate_pagination(
            limit,
            after_id,
        )

        with self.transaction() as cursor:
            cursor.execute(
                """
                SELECT
                    id,
                    dataset_id,
                    source_record_key,
                    raw_text,
                    entity,
                    original_label,
                    ground_truth
                FROM posts
                WHERE dataset_id = %s
                  AND id > %s
                ORDER BY id
                LIMIT %s
                """,
                (
                    dataset_id,
                    after_id,
                    limit,
                ),
            )

            return [self._parse_post(row) for row in cursor.fetchall()]

    def fetch_unprocessed_posts(
        self,
        dataset_id: int,
        *,
        engine: str,
        library_version: str,
        config_hash: str,
        limit: int = 1000,
        after_id: int = 0,
    ) -> list[StoredPost]:

        _validate_id(
            dataset_id,
            "dataset_id",
        )

        _validate_text(
            engine,
            "engine",
            50,
        )

        _validate_text(
            library_version,
            "library_version",
            32,
        )

        _validate_hash(config_hash)

        self._validate_pagination(
            limit,
            after_id,
        )

        with self.transaction() as cursor:
            cursor.execute(
                """
                SELECT
                    p.id,
                    p.dataset_id,
                    p.source_record_key,
                    p.raw_text,
                    p.entity,
                    p.original_label,
                    p.ground_truth
                FROM posts AS p
                WHERE p.dataset_id = %s
                  AND p.id > %s
                  AND NOT EXISTS (
                      SELECT 1
                      FROM sentiment_results AS sr
                      WHERE sr.post_id = p.id
                        AND sr.engine = %s
                        AND sr.library_version = %s
                        AND sr.config_hash = %s
                  )
                ORDER BY p.id
                LIMIT %s
                """,
                (
                    dataset_id,
                    after_id,
                    engine,
                    library_version,
                    config_hash,
                    limit,
                ),
            )

            return [self._parse_post(row) for row in cursor.fetchall()]

    def save_results(
        self,
        records: Sequence[AnalysisRecord],
    ) -> int:
        if not records:
            return 0

        parameters = []

        for record in records:
            if not isinstance(record, AnalysisRecord):
                raise ValueError("All records must be AnalysisRecord instances.")

            result = record.result

            parameters.append(
                (
                    record.post_id,
                    result.engine,
                    record.library_version,
                    record.config_hash,
                    record.cleaned_text,
                    result.label.value,
                    result.positive,
                    result.negative,
                    result.neutral,
                    result.compound,
                )
            )

        with self.transaction() as cursor:
            inserted = 0

            for parameter in parameters:
                cursor.execute(
                    _INSERT_RESULT_SQL,
                    parameter,
                )

                inserted += max(cursor.rowcount, 0)

            return inserted

    def count_posts(
        self,
        dataset_id: int,
    ) -> int:
        _validate_id(
            dataset_id,
            "dataset_id",
        )

        with self.transaction() as cursor:
            cursor.execute(
                """
                SELECT COUNT(*) AS total
                FROM posts
                WHERE dataset_id = %s
                """,
                (dataset_id,),
            )

            return int(cursor.fetchone()["total"])

    def count_results(
        self,
        dataset_id: int,
    ) -> int:
        _validate_id(
            dataset_id,
            "dataset_id",
        )

        with self.transaction() as cursor:
            cursor.execute(
                """
                SELECT COUNT(*) AS total
                FROM sentiment_results AS sr
                INNER JOIN posts AS p
                    ON p.id = sr.post_id
                WHERE p.dataset_id = %s
                """,
                (dataset_id,),
            )

            return int(cursor.fetchone()["total"])

    def fetch_evaluation_rows(
        self,
        dataset_id: int,
        *,
        engine: str,
        library_version: str,
        config_hash: str,
        limit: int = 1000,
        after_id: int = 0,
    ) -> list[dict]:

        _validate_id(dataset_id, "dataset_id")
        _validate_text(engine, "engine", 50)
        _validate_text(library_version, "library_version", 32)
        _validate_hash(config_hash)

        self._validate_pagination(limit, after_id)

        with self.transaction() as cursor:
            cursor.execute(
                """
                SELECT
                    p.id AS post_id,
                    p.entity,
                    p.ground_truth,
                    sr.predicted_label,
                    sr.compound_score
                FROM posts AS p
                INNER JOIN sentiment_results AS sr
                    ON sr.post_id = p.id
                WHERE p.dataset_id = %s
                    AND sr.engine = %s
                    AND sr.library_version = %s
                    AND sr.config_hash = %s
                    AND p.ground_truth IS NOT NULL
                    AND p.id > %s
                ORDER BY p.id
                LIMIT %s
                """,
                (
                    dataset_id,
                    engine,
                    library_version,
                    config_hash,
                    after_id,
                    limit,
                ),
            )
            rows = cursor.fetchall()
            return list(rows) if rows else []

    def get_evaluation_coverage(
        self,
        dataset_id: int,
        *,
        engine: str,
        library_version: str,
        config_hash: str,
    ) -> dict[str, int]:

        _validate_id(dataset_id, "dataset_id")
        _validate_text(engine, "engine", 50)
        _validate_text(library_version, "library_version", 32)
        _validate_hash(config_hash)

        with self.transaction() as cursor:
            cursor.execute(
                """
                SELECT
                    COUNT(p.id) AS total_posts,
                    COUNT(p.ground_truth) AS eligible_posts,
                    COUNT(
                        CASE
                            WHEN p.ground_truth IS NOT NULL
                            THEN sr.id
                        END
                    ) AS evaluated_posts
                FROM posts AS p
                LEFT JOIN sentiment_results AS sr
                    ON sr.post_id = p.id
                    AND sr.engine = %s
                    AND sr.library_version = %s
                    AND sr.config_hash = %s
                WHERE p.dataset_id = %s
                """,
                (
                    engine,
                    library_version,
                    config_hash,
                    dataset_id,
                ),
            )

            row = cursor.fetchone()

            return {
                "total_posts": int(row["total_posts"]),
                "eligible_posts": int(row["eligible_posts"]),
                "evaluated_posts": int(row["evaluated_posts"]),
            }
