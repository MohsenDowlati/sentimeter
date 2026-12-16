import os
from pathlib import Path
from uuid import uuid4

import pytest

from sentimeter import SentimentAnalyzer, __version__

mysql_connector = pytest.importorskip("mysql.connector")
dotenv = pytest.importorskip("dotenv")

pytestmark = pytest.mark.integration

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def connection():
    dotenv.load_dotenv(PROJECT_ROOT / ".env")

    conn = mysql_connector.connect(
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        port=int(os.getenv("MYSQL_PORT", "3307")),
        database=os.environ["MYSQL_DATABASE"],
        user=os.environ["MYSQL_USER"],
        password=os.environ["MYSQL_PASSWORD"],
        charset="utf8mb4",
        autocommit=False,
        connection_timeout=10,
    )

    try:
        yield conn
    finally:
        conn.rollback()
        conn.close()


@pytest.fixture
def cursor(connection):
    db_cursor = connection.cursor(buffered=True)

    try:
        yield db_cursor
    finally:
        db_cursor.close()


@pytest.fixture
def dataset_id(cursor) -> int:

    name = f"__test_dataset_{uuid4().hex}"

    cursor.execute(
        """
        INSERT INTO datasets (
            name,
            source_url,
            description
        )
        VALUES (%s, %s, %s)
        """,
        (
            name,
            "https://example.com/test-dataset",
            "Temporary integration test dataset",
        ),
    )

    return cursor.lastrowid


def insert_post(
    cursor,
    dataset_id: int,
    text: str = "Amazing product!",
    key: str | None = None,
    ground_truth: str | None = "positive",
) -> int:

    cursor.execute(
        """
        INSERT INTO posts (
            dataset_id,
            source_record_key,
            entity,
            raw_text,
            original_label,
            ground_truth
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            dataset_id,
            key or uuid4().hex,
            "Sentimeter",
            text,
            ground_truth,
            ground_truth,
        ),
    )

    return cursor.lastrowid


def test_database_connection(connection) -> None:
    assert connection.is_connected()


def test_database_tables(cursor) -> None:
    cursor.execute("SHOW TABLES")

    tables = {row[0] for row in cursor.fetchall()}

    assert {
        "datasets",
        "posts",
        "sentiment_results",
    }.issubset(tables)


def test_database_character_set(cursor) -> None:
    cursor.execute("SELECT @@character_set_server")

    assert cursor.fetchone()[0] == "utf8mb4"


def test_application_user_is_not_root(cursor) -> None:
    cursor.execute("SELECT CURRENT_USER()")

    user = cursor.fetchone()[0]

    assert user.split("@", 1)[0] != "root"


def test_insert_dataset(
    cursor,
    dataset_id: int,
) -> None:
    cursor.execute(
        """
        SELECT id
        FROM datasets
        WHERE id = %s
        """,
        (dataset_id,),
    )

    assert cursor.fetchone()[0] == dataset_id


def test_unicode_persistence(
    cursor,
    dataset_id: int,
) -> None:
    text = "Excellent! 😍 Café 日本語 سلام"

    post_id = insert_post(
        cursor,
        dataset_id,
        text=text,
    )

    cursor.execute(
        """
        SELECT raw_text
        FROM posts
        WHERE id = %s
        """,
        (post_id,),
    )

    assert cursor.fetchone()[0] == text


def test_duplicate_post_rejected(
    cursor,
    dataset_id: int,
) -> None:
    key = uuid4().hex

    insert_post(
        cursor,
        dataset_id,
        key=key,
    )

    with pytest.raises(mysql_connector.IntegrityError) as exc_info:
        insert_post(
            cursor,
            dataset_id,
            key=key,
        )

    assert exc_info.value.errno == 1062


def test_invalid_foreign_key_rejected(cursor) -> None:
    with pytest.raises(mysql_connector.IntegrityError) as exc_info:
        insert_post(
            cursor,
            dataset_id=0,
        )

    assert exc_info.value.errno == 1452


def test_invalid_ground_truth_rejected(
    cursor,
    dataset_id: int,
) -> None:
    with pytest.raises(mysql_connector.Error) as exc_info:
        insert_post(
            cursor,
            dataset_id,
            ground_truth="unknown",
        )

    assert exc_info.value.errno == 3819


def test_nullable_ground_truth(
    cursor,
    dataset_id: int,
) -> None:
    post_id = insert_post(
        cursor,
        dataset_id,
        ground_truth=None,
    )

    cursor.execute(
        """
        SELECT ground_truth
        FROM posts
        WHERE id = %s
        """,
        (post_id,),
    )

    assert cursor.fetchone()[0] is None


def test_sentiment_result_persistence(
    cursor,
    dataset_id: int,
) -> None:
    text = "I absolutely love this product! 😍"

    post_id = insert_post(
        cursor,
        dataset_id,
        text=text,
    )

    analyzer = SentimentAnalyzer()

    cleaned_text = analyzer.preprocessor.preprocess(text)

    result = analyzer.analyze(text)

    cursor.execute(
        """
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
        """,
        (
            post_id,
            result.engine,
            __version__,
            "a" * 64,
            cleaned_text,
            result.label.value,
            result.positive,
            result.negative,
            result.neutral,
            result.compound,
        ),
    )

    result_id = cursor.lastrowid

    cursor.execute(
        """
        SELECT
            predicted_label,
            compound_score,
            cleaned_text,
            engine
        FROM sentiment_results
        WHERE id = %s
        """,
        (result_id,),
    )

    label, compound, cleaned, engine = cursor.fetchone()

    assert label == result.label.value
    assert float(compound) == pytest.approx(
        result.compound,
        abs=0.000001,
    )
    assert cleaned == cleaned_text
    assert engine == result.engine


def test_invalid_compound_score_rejected(
    cursor,
    dataset_id: int,
) -> None:
    post_id = insert_post(
        cursor,
        dataset_id,
    )

    with pytest.raises(mysql_connector.Error) as exc_info:
        cursor.execute(
            """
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
            """,
            (
                post_id,
                "vader",
                __version__,
                "b" * 64,
                "Example text",
                "positive",
                0.7,
                0.1,
                0.2,
                1.5,
            ),
        )

    assert exc_info.value.errno == 3819


def test_restricted_dataset_deletion(
    cursor,
    dataset_id: int,
) -> None:
    insert_post(
        cursor,
        dataset_id,
    )

    with pytest.raises(mysql_connector.IntegrityError) as exc_info:
        cursor.execute(
            """
            DELETE FROM datasets
            WHERE id = %s
            """,
            (dataset_id,),
        )

    assert exc_info.value.errno == 1451


def test_transaction_rollback(
    connection,
    cursor,
    dataset_id: int,
) -> None:
    connection.rollback()

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM datasets
        WHERE id = %s
        """,
        (dataset_id,),
    )

    assert cursor.fetchone()[0] == 0
