"""Department lab equipment booking module."""

import json
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass

MIN_HOUR: int = 0
MAX_HOUR: int = 24

Writer = Callable[[str, str], None]


def _require_non_empty(value: str, field_name: str) -> str:
    """Validate that a string argument is non-empty and return its trimmed form."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string")
    return value.strip()


def _validate_hours(start_hour: int, end_hour: int) -> None:
    """Validate that [start_hour, end_hour) is a non-empty integer interval within 0..24."""
    if isinstance(start_hour, bool) or not isinstance(start_hour, int):
        raise ValueError("start_hour must be an integer")
    if isinstance(end_hour, bool) or not isinstance(end_hour, int):
        raise ValueError("end_hour must be an integer")
    if start_hour < MIN_HOUR or start_hour >= MAX_HOUR:
        raise ValueError(f"start_hour must be between {MIN_HOUR} and {MAX_HOUR - 1}")
    if end_hour <= MIN_HOUR or end_hour > MAX_HOUR:
        raise ValueError(f"end_hour must be between {MIN_HOUR + 1} and {MAX_HOUR}")
    if start_hour >= end_hour:
        raise ValueError("end_hour must be greater than start_hour")


def _overlaps(first: "Booking", second: "Booking") -> bool:
    """Return True if two bookings reserve the same equipment over overlapping hours."""
    return (
        first.equipment_id == second.equipment_id
        and first.start_hour < second.end_hour
        and second.start_hour < first.end_hour
    )


@dataclass(frozen=True)
class Booking:
    """A reservation for one piece of lab equipment over an integer hour range [start, end)."""

    equipment_id: str
    member: str
    start_hour: int
    end_hour: int

    def __post_init__(self) -> None:
        clean_equipment = _require_non_empty(self.equipment_id, "equipment_id")
        clean_member = _require_non_empty(self.member, "member")
        _validate_hours(self.start_hour, self.end_hour)
        object.__setattr__(self, "equipment_id", clean_equipment)
        object.__setattr__(self, "member", clean_member)


def reserve_equipment(
    bookings: list[Booking],
    equipment_id: str,
    member: str,
    start_hour: int,
    end_hour: int,
) -> Booking:
    """Reserve equipment for [start_hour, end_hour) if no existing booking overlaps."""
    candidate = Booking(
        equipment_id=equipment_id,
        member=member,
        start_hour=start_hour,
        end_hour=end_hour,
    )
    for existing in bookings:
        if _overlaps(existing, candidate):
            raise ValueError(
                f"equipment '{candidate.equipment_id}' is already booked during "
                f"{existing.start_hour}:00-{existing.end_hour}:00"
            )
    bookings.append(candidate)
    return candidate


def available_hours(bookings: Sequence[Booking], equipment_id: str) -> list[tuple[int, int]]:
    """Return unbooked [start, end) hour ranges for an equipment item across the 0..24 day."""
    target = _require_non_empty(equipment_id, "equipment_id")
    reserved = sorted((b.start_hour, b.end_hour) for b in bookings if b.equipment_id == target)
    free: list[tuple[int, int]] = []
    cursor = MIN_HOUR
    for start, end in reserved:
        if start > cursor:
            free.append((cursor, start))
        if end > cursor:
            cursor = end
    if cursor < MAX_HOUR:
        free.append((cursor, MAX_HOUR))
    return free


def write_file(path: str, text: str) -> None:
    """Write text content to disk encoded as UTF-8."""
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def save_bookings(
    bookings: Sequence[Booking],
    path: str,
    write: Writer = write_file,
) -> str:
    """Serialize bookings to JSON and persist them using the injected writer."""
    target_path = _require_non_empty(path, "path")
    payload = json.dumps([asdict(booking) for booking in bookings], indent=2) + "\n"
    write(target_path, payload)
    return payload
