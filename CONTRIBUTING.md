# Contributing to Sentimeter

Thank you for your interest in contributing.

## Development Setup

Requirements:

- Python supported by pyproject.toml
- uv
- Docker and Docker Compose
- Git

Clone the repository and synchronize dependencies:

```bash
uv sync --locked --all-extras --all-groups
```

## Branching Strategy

- main: stable releases
- develop: ongoing development
- feature/*: new features
- fix/*: bug fixes
- release/*: release preparation

Create branches from develop unless addressing an urgent
stable-release issue.

## Commit Conventions

Sentimeter follows Conventional Commits.

Examples:

- feat: add sentiment classification functionality
- fix: correct MySQL transaction handling
- test: add evaluation regression tests
- docs: update installation instructions
- chore: update development dependencies
- ci: improve continuous integration workflow

## Quality Checks

Run local checks:

```bash
uv run python scripts/quality.py
```

## Integration Testing

Create the test environment:

```bash
cp .env.test.example .env.test
```

Start the isolated database:

```bash
docker compose -p sentimeter-test \
    -f compose.test.yaml up -d --wait
```

Run the complete quality suite:

```bash
uv run python scripts/quality.py \
    --integration --security --build
```

Stop the test infrastructure:

```bash
docker compose -p sentimeter-test \
    -f compose.test.yaml down -v
```

Never execute integration tests against a production
or development database.

## Pull Requests

Pull requests should:

- Target develop.
- Include focused implementation changes.
- Include relevant automated tests.
- Pass all required CI checks.
- Document public API changes.
- Avoid committing secrets or raw datasets.

## Code Coverage

The combined test suite must achieve at least
90 percent overall coverage.

Coverage alone does not guarantee test quality.
Tests should verify meaningful behavior and edge cases.