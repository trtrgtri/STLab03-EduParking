"""Minh chứng code review Phần 4 (đoạn A, B, C, D), chạy trên parking_app v2."""
from datetime import datetime

import pytest

from parking_app import ParkingLot, parking_fee

IN = datetime(2026, 12, 1, 8, 0)


# ----- Đoạn A: try/except không bao giờ đỏ -----
def parking_fee_forgot_check(vehicle, hours):        # giả lập bản lỗi: quên kiểm tra loại xe
    return 20_000


def test_A_bad_passes_even_when_no_error_is_raised():
    try:
        parking_fee_forgot_check("TRUCK", 1)
    except ValueError:
        assert True                                  # không có lỗi -> nhánh này không chạy -> vẫn PASS


def test_A_fixed_unknown_vehicle_raises():
    with pytest.raises(ValueError, match="INVALID_VEHICLE"):
        parking_fee("TRUCK", 1)


# ----- Đoạn B: hai lệnh trong pytest.raises + biển số 4 chữ số -----
def test_B_bad_catches_the_wrong_error():
    lot = ParkingLot(2)
    with pytest.raises(ValueError) as info:
        lot.check_in("59A-1111", "CAR", IN)          # biển 4 số -> NOT_ALLOWED ngay lệnh đầu
        lot.check_in("59A-1111", "CAR", IN)          # không bao giờ chạy tới
    assert str(info.value) == "NOT_ALLOWED"          # lỗi bắt được KHÔNG phải ALREADY_INSIDE


def test_B_fixed_same_plate_raises_already_inside():
    lot = ParkingLot(2)
    lot.check_in("59A-11111", "CAR", IN)             # Arrange đặt ngoài raises
    with pytest.raises(ValueError, match="ALREADY_INSIDE"):
        lot.check_in("59A-11111", "CAR", IN)         # chỉ 1 lệnh trong raises
    assert lot.occupied == 1


# ----- Đoạn C: expected chép lại công thức của code -----
def test_C_fixed_motorbike_6_hours_costs_9000():
    assert parking_fee("MOTORBIKE", 6) == 9_000      # tính tay từ REQ-03: 5.000 + 2 x 2.000


# ----- Đoạn D: dùng chung dữ liệu -----
class TestDBadSharedLot:
    lot = ParkingLot(1)                              # thuộc tính lớp -> các test dùng chung một bãi

    def test_positive_check_in(self):
        self.lot.check_in("59A-11111", "CAR", IN)
        assert self.lot.occupied == 1

    def test_positive_lot_starts_empty(self):
        assert self.lot.occupied == 0                # FAIL: test trước đã làm occupied = 1


class TestDFixedSetupMethod:
    def setup_method(self):
        self.lot = ParkingLot(1)                     # mỗi test một bãi mới

    def test_positive_check_in(self):
        self.lot.check_in("59A-11111", "CAR", IN)
        assert self.lot.occupied == 1

    def test_positive_lot_starts_empty(self):
        assert self.lot.occupied == 0
