# AI Usage Declaration — Open Ended Lab

## What AI generated
- Scaffolded the `lab-equipment-booking` repository configuration (`pyproject.toml`, `.gitignore`, `.github/workflows/ci.yml`, `README.md`).
- Drafted the `Booking` frozen dataclass, helper functions (`_require_non_empty`, `_validate_hours`, `_overlaps`), core operations (`reserve_equipment`, `available_hours`), and the Dependency Inversion JSON exporter (`save_bookings`, `write_file`) in `booking.py`.
- Drafted the `tests/test_booking.py` suite including parametrized invalid-input tests, overlap boundary cases, and fake-writer tests.
- Assisted in building the PDF summary report and terminal evidence screenshots outside the repository.

## What I checked or changed
- Enforced test-first commits in Git history: committed failing tests before creating `booking.py` (commit `3bb172b`) and committed failing `save_bookings` tests before implementing `save_bookings` (commit `95a9ddb`).
- Checked Python's `isinstance(True, int)` edge case so boolean values (`True`/`False`) passed as `start_hour` or `end_hour` raise `ValueError` instead of being treated as `1` or `0`.
- Performed a dedicated behavior-preserving refactoring commit (`ec6ff1a`) extracting `MIN_HOUR`, `MAX_HOUR`, `_require_non_empty`, `_validate_hours`, and `_overlaps` without touching `tests/test_booking.py`.
- Verified `pytest`, `ruff check .`, and `mypy .` (`strict = true`) both locally and on a fresh clone with `pip install -r requirements.txt`.

## What I rejected and why
- Rejected using floating-point hours or full `datetime` scheduling objects, because the problem specifies hour slots (`start hour` to `end hour`) and integer half-open intervals `[start_hour, end_hour)` keep overlap arithmetic exact (`first.start_hour < second.end_hour and second.start_hour < first.end_hour`).
- Rejected adding `print()` or `input()` calls inside `booking.py` so the module stays pure, importable, and side-effect free.
- Rejected creating an abstract `Writer` base class hierarchy; a `Callable[[str, str], None]` type alias with a `write_file` default is simpler and idiomatic in Python.
