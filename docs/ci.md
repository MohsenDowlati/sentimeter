# Continuous Integration

Sentimeter uses GitHub Actions to automate code quality,
testing, security scanning, and package validation.

## CI Workflow

The CI workflow runs on pushes and pull requests.

It includes:

1. Ruff linting and formatting.
2. Mypy static type checking.
3. Python compatibility matrix testing.
4. Isolated MySQL integration tests.
5. Combined coverage enforcement.
6. Package distribution builds.
7. Wheel installation smoke tests.

## Security Workflow

The security workflow runs on pull requests,
protected-branch pushes, and a weekly schedule.

It uses Bandit for source code analysis and pip-audit
for dependency vulnerability scanning.

## Release Workflow

Version tags trigger release validation.

The release workflow verifies version consistency,
runs the complete test suite, builds distributions,
and generates SHA-256 checksums.

Package publication is handled separately.

## Local Quality Checks

```bash
uv sync --locked --all-extras --all-groups

uv run python scripts/quality.py
```

## Coverage

The complete test suite must achieve at least 90 percent
overall coverage.

Coverage and test reports are available as GitHub
Actions artifacts.

## Test Database

Integration tests use a disposable MySQL instance
on port 3307.

The development database is not used for CI testing.

## Reproducibility

Dependencies are synchronized using uv.lock.

CI uses locked dependency resolution and explicit
Python versions.

Container image digests and GitHub Action commit SHAs
may be pinned for stronger supply-chain reproducibility.