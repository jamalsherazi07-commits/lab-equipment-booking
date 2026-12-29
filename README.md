# lab-equipment-booking

[![CI](https://github.com/jamalsherazi07-commits/lab-equipment-booking/actions/workflows/ci.yml/badge.svg)](https://github.com/jamalsherazi07-commits/lab-equipment-booking/actions/workflows/ci.yml)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![mypy strict](https://img.shields.io/badge/mypy-strict-blue)](https://mypy-lang.org/)

A small, strictly typed Python module for reserving department laboratory equipment without time-slot overlaps.

---

## Features & Rules

- **`Booking` dataclass** (`frozen=True`):
  - `equipment_id: str` — non-empty, whitespace-trimmed equipment identifier (e.g. `"SCOPE-01"`).
  - `member: str` — non-empty, whitespace-trimmed researcher/student name (e.g. `"Ayesha"`).
  - `start_hour: int`, `end_hour: int` — integer hours in `[0, 24]` with `0 <= start_hour < end_hour <= 24` (`bool` values are rejected).
- **`reserve_equipment(bookings, equipment_id, member, start_hour, end_hour) -> Booking`**:
  - Rejects overlapping reservations on the same `equipment_id` (`ValueError`), leaving `bookings` unchanged.
  - Allows back-to-back touching slots (e.g. `[9, 11)` followed by `[11, 13)`) and concurrent slots on different equipment.
- **`available_hours(bookings, equipment_id) -> list[tuple[int, int]]`**:
  - Computes remaining free `(start, end)` intervals across `0..24` for a given equipment ID.
- **`save_bookings(bookings, path, write=write_file) -> str`** *(Dependency Inversion)*:
  - Serializes bookings to UTF-8 JSON and writes via an injectable `write(path, text)` callable so unit tests can use an in-memory fake writer without touching disk.

---

## Fresh-Clone Setup & Verification

```bash
git clone https://github.com/jamalsherazi07-commits/lab-equipment-booking.git
cd lab-equipment-booking

python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
pytest
ruff check .
mypy .
```

---

## Usage Example

```python
from booking import Booking, available_hours, reserve_equipment, save_bookings

bookings: list[Booking] = []
reserve_equipment(bookings, "SCOPE-01", "Ayesha", 9, 11)
reserve_equipment(bookings, "SCOPE-01", "Bilal", 11, 13)

print(available_hours(bookings, "SCOPE-01"))
# [(0, 9), (13, 24)]

save_bookings(bookings, "bookings.json")
```
