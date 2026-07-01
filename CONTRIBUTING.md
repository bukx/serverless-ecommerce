# Contributing

## Local setup

1. Create a virtual environment with Python 3.12 or newer.
2. Install the project and dev tooling with `python -m pip install -e .[dev]`.
3. Run checks before opening a pull request:
   - `PYTHONPATH=src python -m unittest discover -s tests`
   - `python -m ruff check .`
   - `python -m mypy src tests`

## Pull requests

- Keep checkout, order, and payment changes focused and test-backed.
- Update docs when API behavior or sample payloads change.
- Make sure CI is green before requesting review.
