"""Department lab equipment booking module."""

from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Booking:
    """A reservation for one piece of lab equipment over an integer hour range [start, end)."""

    equipment_id: str
    member: str
    start_hour: int
    end_hour: int

    def __post_init__(self) -> None:
        if not isinstance(self.equipment_id, str) or not self.equipment_id.strip():
            raise ValueError("equipment_id must be a non-empty string")
        if not isinstance(self.member, str) or not self.member.strip():
            raise ValueError("member must be a non-empty string")
        if isinstance(self.start_hour, bool) or not isinstance(self.start_hour, int):
            raise ValueError("start_hour must be an integer")
        if isinstance(self.end_hour, bool) or not isinstance(self.end_hour, int):
            raise ValueError("end_hour must be an integer")
        if self.start_hour < 0 or self.start_hour >= 24:
            raise ValueError("start_hour must be between 0 and 23")
        if self.end_hour <= 0 or self.end_hour > 24:
            raise ValueError("end_hour must be between 1 and 24")
        if self.start_hour >= self.end_hour:
            raise ValueError("end_hour must be greater than start_hour")
        object.__setattr__(self, "equipment_id", self.equipment_id.strip())
        object.__setattr__(self, "member", self.member.strip())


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
        if existing.equipment_id == candidate.equipment_id and (
            existing.start_hour < candidate.end_hour and candidate.start_hour < existing.end_hour
        ):
            raise ValueError(
                f"equipment '{candidate.equipment_id}' is already booked during "
                f"{existing.start_hour}:00-{existing.end_hour}:00"
            )
    bookings.append(candidate)
    return candidate


def available_hours(bookings: Sequence[Booking], equipment_id: str) -> list[tuple[int, int]]:
    """Return unbooked [start, end) hour ranges for an equipment item across the 0..24 day."""
    if not isinstance(equipment_id, str) or not equipment_id.strip():
        raise ValueError("equipment_id must be a non-empty string")
    target = equipment_id.strip()
    reserved = sorted(
        (b.start_hour, b.end_hour) for b in bookings if b.equipment_id == target
    )
    free: list[tuple[int, int]] = []
    cursor = 0
    for start, end in reserved:
        if start > cursor:
            free.append((cursor, start))
        if end > cursor:
            cursor = end
    if cursor < 24:
        free.append((cursor, 24))
    return free
