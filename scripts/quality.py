import argparse
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_command(command: list[str]) -> None:

    print(
        f"\n>>> {' '.join(command)}",
        flush=True,
    )

    subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        check=True,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Sentimeter quality checks.")

    parser.add_argument(
        "--integration",
        action="store_true",
        help="Include isolated MySQL integration tests.",
    )

    parser.add_argument(
        "--security",
        action="store_true",
        help="Include security scans.",
    )

    parser.add_argument(
        "--build",
        action="store_true",
        help="Build and validate package distributions.",
    )

    args = parser.parse_args()

    try:
        run_command(
            [
                "uv",
                "run",
                "--no-sync",
                "ruff",
                "check",
                ".",
            ]
        )

        run_command(
            [
                "uv",
                "run",
                "--no-sync",
                "ruff",
                "format",
                "--check",
                ".",
            ]
        )

        run_command(
            [
                "uv",
                "run",
                "--no-sync",
                "mypy",
                "src/sentimeter",
            ]
        )

        pytest_command = [
            "uv",
            "run",
            "--no-sync",
            "pytest",
        ]

        if args.integration:
            pytest_command.extend(
                [
                    "--run-integration",
                    "--cov=sentimeter",
                    "--cov-report=term-missing",
                    "--cov-report=xml",
                    "--cov-fail-under=90",
                ]
            )
        else:
            pytest_command.extend(
                [
                    "-m",
                    "not integration",
                ]
            )

        run_command(pytest_command)

        if args.security:
            run_command(
                [
                    "uv",
                    "run",
                    "--no-sync",
                    "bandit",
                    "-r",
                    "src/sentimeter",
                    "scripts",
                    "-c",
                    "pyproject.toml",
                    "-ll",
                    "-ii",
                ]
            )

            run_command(
                [
                    "uv",
                    "run",
                    "--no-sync",
                    "pip-audit",
                    "--local",
                ]
            )

        if args.build:
            run_command(["uv", "build"])

            run_command(
                [
                    "uv",
                    "run",
                    "--no-sync",
                    "twine",
                    "check",
                    "--strict",
                    "dist/*",
                ]
            )

        print("\nAll requested quality checks passed.")

        return 0

    except subprocess.CalledProcessError as exc:
        print(
            f"\nQuality check failed: exit code {exc.returncode}",
            file=sys.stderr,
        )

        return exc.returncode

    except OSError as exc:
        print(
            f"\nUnable to execute quality check: {exc}",
            file=sys.stderr,
        )

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
