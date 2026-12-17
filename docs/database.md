# Database Infrastructure

Sentimeter uses MySQL 8.4 LTS as its optional relational database backend.

The database infrastructure is deployed using Docker Compose. Installing MySQL directly on the host operating system is not required.

## Architecture

- MySQL 8.4 LTS
- InnoDB storage engine
- Persistent Docker volume
- Dedicated Docker network
- Localhost-only port binding
- Environment-based configuration
- Automatic schema initialization
- Database health checks
- UTF-8 Unicode support using utf8mb4

## Configuration

Create a local environment file:

```bash
cp .env.example .env
```

Replace the example database passwords with strong passwords.

The `.env` file must not be committed to version control.

## Starting the Database

```bash
docker compose up -d --wait
```

Check service status:

```bash
docker compose ps
```

Inspect database logs:

```bash
docker compose logs mysql
```

## Connection Configuration

| Parameter | Default |
|---|---|
| Host | 127.0.0.1 |
| Port | 3307 |
| Database | sentimeter |
| Application user | sentimeter |
| Character set | utf8mb4 |
| Time zone | UTC |

## Database Schema

### datasets

Stores dataset metadata, source URLs, descriptions, and import timestamps.

### posts

Stores raw social media posts, dataset references, source record identifiers, entities, original labels, and normalized ground-truth labels.

### sentiment_results

Stores versioned sentiment predictions, cleaned text, engine identifiers, configuration hashes, sentiment scores, and analysis timestamps.

## Data Integrity

The schema uses primary keys, foreign keys, unique constraints, check constraints, and indexes.

Duplicate posts are prevented using dataset-specific source record identifiers.

Duplicate analysis results are prevented using the combination of post identifier, engine, library version, and configuration hash.

## Verification

Install the optional database dependencies:

```bash
uv sync --all-extras --all-groups
```

Run the database verification script:

```bash
uv run --extra mysql python scripts/check_database.py
```

Run integration tests:

```bash
uv run --extra mysql pytest -m integration -v
```

Run unit tests independently:

```bash
uv run pytest -m "not integration" -v
```

## Persistence

Database records are stored in a named Docker volume.

Removing or recreating the MySQL container does not delete the database volume.

```bash
docker compose down
docker compose up -d --wait
```

## Schema Initialization

The initial database schema is defined in `sql/schema.sql`.

It is automatically executed when MySQL initializes an empty data directory.

Updating the schema file does not automatically migrate an existing database.

## Database Reset

For disposable development environments only:

```bash
docker compose down -v
docker compose up -d --wait
```

Warning: this permanently removes the project's database volume.

## Repository Integration

The optional MySQL integration is exposed through
`sentimeter.integrations.mysql`.

The repository provides:

- Environment-based configuration.
- Managed database connections.
- Transaction commit and rollback.
- Parameterized SQL statements.
- Batch post insertion.
- Keyset pagination.
- Retrieval of unprocessed posts.
- Versioned analysis persistence.
- Duplicate-safe writes.

Each repository operation uses its own database transaction.

## Current Limitations

- Connection pooling is not implemented.
- The repository is synchronous.
- Database schema migrations are not automated.
- Automatic configuration hashing supports the built-in
  VADER engine only.
- Existing records are preserved during duplicate imports.
- Analysis configuration hashes identify settings but do
  not reconstruct their original values.
- Integration tests require a dedicated development database.

## Security Considerations

- Application connections use a non-root MySQL account.
- Database ports are bound to localhost.
- Credentials are excluded from Git.
- The schema initialization file is mounted read-only.
- The local deployment is intended for development and evaluation, not public production exposure.

## Library Independence

The Sentimeter core library does not require MySQL or Docker. Database functionality is provided as an optional integration.