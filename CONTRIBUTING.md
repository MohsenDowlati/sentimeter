# Contributing to Sentimeter

## Branching Strategy

The project follows a lightweight Git Flow strategy.

- `main`: stable releases.
- `develop`: ongoing development.
- `feature/*`: new features.
- `fix/*`: bug fixes.
- `release/*`: release preparation.
- `hotfix/*`: urgent production fixes.

Feature branches must be created from `develop` and merged into `develop` through pull requests.

## Commit Convention

The project follows Conventional Commits.

Examples:

```text
feat(analyzer): implement sentiment classification
fix(preprocessing): handle empty input
test(engine): add classification boundary tests
docs: update public API documentation
```

## Development Setup

```bash
uv sync --all-extras --all-groups
```

## Quality Checks

Before submitting a pull request, run:

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest -v
```

All quality checks must pass before merging.

## Versioning

The project follows Semantic Versioning.

- MAJOR: incompatible public API changes.
- MINOR: backward-compatible functionality.
- PATCH: backward-compatible bug fixes.

Versions below 1.0.0 represent initial development.

## Pull Requests

Pull requests should describe the implemented changes, testing performed, and any relevant limitations.