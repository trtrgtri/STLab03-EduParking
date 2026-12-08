"""Unit test cho PHẦN A (REQ-01 đến REQ-05): các hàm thuần của EduParking."""
from datetime import datetime, timedelta

import pytest

from parking_app import is_valid_plate, occupancy_rate, parked_hours, parking_fee

IN = datetime(2026, 12, 1, 8, 0)      # giờ vào cố định -> chạy lúc nào cũng ra cùng kết quả


def after(minutes):
    """Thời điểm sau giờ vào `minutes` phút."""
    return IN + timedelta(minutes=minutes)


class TestReq01Plate:
    def test_positive_standard_plate_is_valid(self):
        assert is_valid_plate("59A-12345")

    @pytest.mark.parametrize("plate", [
        "", "59a-12345", "59A12345", "5A-12345", "59AB-12345",
        "59A-1234", "59A-123456", "59A-1234X", " 59A-12345",
    ])
    def test_negative_wrong_format_is_invalid(self, plate):
        assert not is_valid_plate(plate)

    @pytest.mark.parametrize("plate", ["00A-00000", "99Z-99999"])
    def test_edge_smallest_and_largest_plate_are_valid(self, plate):
        assert is_valid_plate(plate)


class TestReq02ParkedHours:
    @pytest.mark.parametrize("minutes, expected", [(90, 2), (150, 3), (1441, 25)])
    def test_positive_partial_hour_is_rounded_up(self, minutes, expected):
        time_out = after(minutes)                  # Arrange
        hours = parked_hours(IN, time_out)         # Act
        assert hours == expected                   # Assert

    def test_negative_time_out_before_time_in_raises(self):
        with pytest.raises(ValueError, match="INVALID_TIME"):
            parked_hours(IN, after(-1))

    @pytest.mark.parametrize("minutes, expected", [
        (0, 1), (1, 1), (59, 1), (60, 1), (61, 2), (120, 2), (121, 3),
    ])
    def test_edge_minimum_one_hour_and_exact_hours(self, minutes, expected):
        assert parked_hours(IN, after(minutes)) == expected


class TestReq03MotorbikeFee:
    @pytest.mark.parametrize("hours, expected", [(2, 5_000), (6, 9_000)])
    def test_positive_fee_inside_and_after_base_block(self, hours, expected):
        assert parking_fee("MOTORBIKE", hours) == expected

    @pytest.mark.parametrize("hours", [0, -1])
    def test_negative_hours_below_one_raise(self, hours):
        with pytest.raises(ValueError, match="INVALID_HOURS"):
            parking_fee("MOTORBIKE", hours)

    @pytest.mark.parametrize("hours, expected", [
        (1, 5_000), (4, 5_000), (5, 7_000), (16, 29_000), (17, 30_000), (18, 30_000),
    ])
    def test_edge_base_block_and_cap(self, hours, expected):
        assert parking_fee("MOTORBIKE", hours) == expected


class TestReq04CarFee:
    @pytest.mark.parametrize("hours, expected", [(1, 20_000), (5, 50_000)])
    def test_positive_fee_inside_and_after_base_block(self, hours, expected):
        assert parking_fee("CAR", hours) == expected

    @pytest.mark.parametrize("vehicle", ["TRUCK", "car", ""])
    def test_negative_unknown_vehicle_raises(self, vehicle):
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            parking_fee(vehicle, 1)

    @pytest.mark.parametrize("hours, expected", [
        (2, 20_000), (3, 30_000), (19, 190_000), (20, 200_000), (21, 200_000),
    ])
    def test_edge_base_block_and_cap(self, hours, expected):
        assert parking_fee("CAR", hours) == expected


class TestReq05Occupancy:
    def test_positive_rate_is_float(self):
        assert occupancy_rate(1, 3) == pytest.approx(33.3333, abs=1e-4)

    def test_positive_half_full_lot(self):
        assert occupancy_rate(25, 50) == pytest.approx(50.0)

    @pytest.mark.parametrize("capacity", [0, -5])
    def test_negative_non_positive_capacity_raises(self, capacity):
        with pytest.raises(ValueError, match="INVALID_CAPACITY"):
            occupancy_rate(0, capacity)

    @pytest.mark.parametrize("occupied, expected", [(0, 0.0), (10, 100.0)])
    def test_edge_empty_and_full_lot(self, occupied, expected):
        assert occupancy_rate(occupied, 10) == pytest.approx(expected)
