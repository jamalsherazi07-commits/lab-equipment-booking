"""Tests for the lab equipment booking module."""

import json

import pytest

from booking import Booking, available_hours, reserve_equipment, save_bookings


def test_booking_creation_normalizes_whitespace() -> None:
    booking = Booking(equipment_id="  SCOPE-01 ", member=" Ayesha ", start_hour=9, end_hour=11)
    assert booking.equipment_id == "SCOPE-01"
    assert booking.member == "Ayesha"
    assert booking.start_hour == 9
    assert booking.end_hour == 11


def test_reserve_equipment_succeeds_for_valid_slots() -> None:
    bookings: list[Booking] = []
    first = reserve_equipment(bookings, "SCOPE-01", "Ayesha", 9, 11)
    second = reserve_equipment(bookings, "SCOPE-01", "Bilal", 14, 16)

    assert len(bookings) == 2
    assert bookings == [first, second]


def test_back_to_back_bookings_on_same_equipment_do_not_overlap() -> None:
    bookings: list[Booking] = []
    reserve_equipment(bookings, "SCOPE-01", "Ayesha", 9, 11)
    second = reserve_equipment(bookings, "SCOPE-01", "Bilal", 11, 13)

    assert second.start_hour == 11
    assert len(bookings) == 2


def test_full_day_and_final_hour_boundaries() -> None:
    full_day_bookings: list[Booking] = []
    full_day = reserve_equipment(full_day_bookings, "CNC-02", "Chen", 0, 24)
    assert (full_day.start_hour, full_day.end_hour) == (0, 24)
    assert available_hours(full_day_bookings, "CNC-02") == []

    late_bookings: list[Booking] = []
    late_slot = reserve_equipment(late_bookings, "CNC-02", "Chen", 23, 24)
    assert (late_slot.start_hour, late_slot.end_hour) == (23, 24)
    assert available_hours(late_bookings, "CNC-02") == [(0, 23)]


def test_same_hours_on_different_equipment_are_allowed() -> None:
    bookings: list[Booking] = []
    reserve_equipment(bookings, "SCOPE-01", "Ayesha", 10, 12)
    reserve_equipment(bookings, "SPEC-04", "Bilal", 10, 12)

    assert len(bookings) == 2


@pytest.mark.parametrize(
    ("new_start", "new_end"),
    [
        pytest.param(9, 12, id="exact-match"),
        pytest.param(10, 11, id="strictly-inside"),
        pytest.param(8, 13, id="enclosing"),
        pytest.param(11, 13, id="partial-end-overlap"),
        pytest.param(8, 10, id="partial-start-overlap"),
    ],
)
def test_overlapping_bookings_are_rejected(new_start: int, new_end: int) -> None:
    bookings: list[Booking] = [Booking("SCOPE-01", "Ayesha", 9, 12)]

    with pytest.raises(ValueError, match="already booked"):
        reserve_equipment(bookings, "SCOPE-01", "Bilal", new_start, new_end)

    assert len(bookings) == 1


@pytest.mark.parametrize(
    ("equipment_id", "member", "start_hour", "end_hour", "expected_msg"),
    [
        pytest.param("", "Ayesha", 9, 10, "equipment_id", id="empty-equipment"),
        pytest.param("   ", "Ayesha", 9, 10, "equipment_id", id="blank-equipment"),
        pytest.param("SCOPE-01", "", 9, 10, "member", id="empty-member"),
        pytest.param("SCOPE-01", "  \t ", 9, 10, "member", id="blank-member"),
        pytest.param("SCOPE-01", "Ayesha", -1, 10, "start_hour", id="negative-start"),
        pytest.param("SCOPE-01", "Ayesha", 24, 25, "start_hour", id="start-at-24"),
        pytest.param("SCOPE-01", "Ayesha", 0, 0, "end_hour", id="end-at-0"),
        pytest.param("SCOPE-01", "Ayesha", 20, 25, "end_hour", id="end-past-24"),
        pytest.param("SCOPE-01", "Ayesha", 10, 10, "greater than", id="zero-duration"),
        pytest.param("SCOPE-01", "Ayesha", 14, 12, "greater than", id="reversed-hours"),
        pytest.param("SCOPE-01", "Ayesha", True, 10, "integer", id="bool-start"),
        pytest.param("SCOPE-01", "Ayesha", 9, False, "integer", id="bool-end"),
    ],
)
def test_invalid_booking_inputs_raise_value_error(
    equipment_id: str,
    member: str,
    start_hour: int,
    end_hour: int,
    expected_msg: str,
) -> None:
    with pytest.raises(ValueError, match=expected_msg):
        Booking(
            equipment_id=equipment_id,
            member=member,
            start_hour=start_hour,
            end_hour=end_hour,
        )


def test_available_hours_returns_free_gaps() -> None:
    bookings: list[Booking] = [
        Booking("SCOPE-01", "Bilal", 11, 14),
        Booking("SCOPE-01", "Ayesha", 9, 11),
        Booking("SCOPE-01", "Chen", 18, 20),
        Booking("OTHER-99", "Dan", 0, 24),
    ]

    assert available_hours(bookings, "SCOPE-01") == [(0, 9), (14, 18), (20, 24)]
    assert available_hours(bookings, "UNUSED-01") == [(0, 24)]


def test_available_hours_rejects_empty_equipment_id() -> None:
    with pytest.raises(ValueError, match="equipment_id"):
        available_hours([], "   ")


def test_save_bookings_passes_json_to_injected_writer() -> None:
    written: list[tuple[str, str]] = []

    def fake_write(path: str, text: str) -> None:
        written.append((path, text))

    bookings = [
        Booking("SCOPE-01", "Ayesha", 9, 11),
        Booking("CNC-02", "Bilal", 13, 15),
    ]
    payload = save_bookings(bookings, "bookings.json", write=fake_write)

    assert len(written) == 1
    assert written[0][0] == "bookings.json"
    assert written[0][1] == payload
    assert json.loads(payload) == [
        {"equipment_id": "SCOPE-01", "member": "Ayesha", "start_hour": 9, "end_hour": 11},
        {"equipment_id": "CNC-02", "member": "Bilal", "start_hour": 13, "end_hour": 15},
    ]


def test_save_bookings_empty_list_writes_empty_json_array() -> None:
    written: list[tuple[str, str]] = []

    def fake_write(path: str, text: str) -> None:
        written.append((path, text))

    payload = save_bookings([], "empty.json", write=fake_write)

    assert payload == "[]\n"
    assert written == [("empty.json", "[]\n")]


def test_save_bookings_rejects_empty_path_without_writing() -> None:
    written: list[tuple[str, str]] = []

    def fake_write(path: str, text: str) -> None:
        written.append((path, text))

    with pytest.raises(ValueError, match="path"):
        save_bookings([Booking("SCOPE-01", "Ayesha", 9, 11)], "   ", write=fake_write)

    assert written == []
