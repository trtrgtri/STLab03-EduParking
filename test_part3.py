"""Minh chứng cho Phần 3 (Problem Solving), chạy trên parking_app v2.

- Test thường: hành vi HIỆN TẠI đúng theo requirement.
- xfail(strict=True): hành vi MỚI của change request / cách hiểu chưa được duyệt.
  Hiện tại phải FAIL (hiện là XFAIL); khi code đổi theo quyết định mới, xfail được gỡ.
"""
from datetime import datetime, timedelta

import pytest

from parking_app import ParkingLot, parking_fee

IN = datetime(2026, 12, 1, 8, 0)
PLATE = "59A-12345"


def after(minutes):
    return IN + timedelta(minutes=minutes)


class LotCase:
    def setup_method(self):
        self.lot = ParkingLot(2)


class TestProblem31FreeFirst15Minutes(LotCase):
    @pytest.mark.xfail(strict=True, reason="CR 3.1 chưa cài: <= 15 phút miễn phí")
    def test_edge_15_minutes_is_free(self):
        self.lot.check_in(PLATE, "MOTORBIKE", IN)
        assert self.lot.check_out(PLATE, after(15)) == 0

    def test_edge_16_minutes_is_charged(self):
        self.lot.check_in(PLATE, "MOTORBIKE", IN)
        assert self.lot.check_out(PLATE, after(16)) == 5_000


class TestProblem32LowercasePlate(LotCase):
    def test_negative_lowercase_plate_rejected_by_current_req(self):
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in("59a-12345", "CAR", IN)
        assert self.lot.occupied == 0

    @pytest.mark.xfail(strict=True, reason="Chờ BA/PO: có chuẩn hoá biển số bằng .upper() không")
    def test_positive_lowercase_in_uppercase_out_if_normalized(self):
        self.lot.check_in("59a-12345", "CAR", IN)
        assert self.lot.check_out("59A-12345", after(60)) == 20_000


class TestProblem33InvalidTimeOnCheckOut(LotCase):
    def setup_method(self):
        super().setup_method()
        self.lot.check_in(PLATE, "CAR", IN)

    def test_negative_time_out_before_time_in_raises(self):
        with pytest.raises(ValueError, match="INVALID_TIME"):
            self.lot.check_out(PLATE, after(-5))

    def test_negative_invalid_time_keeps_vehicle_occupied_revenue(self):
        with pytest.raises(ValueError):
            self.lot.check_out(PLATE, after(-5))
        assert PLATE in self.lot.inside
        assert self.lot.occupied == 1
        assert self.lot.revenue == 0

    def test_positive_check_out_again_with_correct_time(self):
        with pytest.raises(ValueError):
            self.lot.check_out(PLATE, after(-5))
        assert self.lot.check_out(PLATE, after(30)) == 20_000


class TestProblem35CarPriceChange:
    """CR 3.5: CAR 25.000d cho 2 gio dau, tran 250.000d. Hien tai phai XFAIL."""

    @pytest.mark.xfail(strict=True, reason="CR 3.5 chua cai: gia goi CAR moi 25.000")
    def test_edge_car_2_hours_new_price(self):
        assert parking_fee("CAR", 2) == 25_000

    @pytest.mark.xfail(strict=True, reason="CR 3.5 chua cai: tran CAR moi 250.000")
    def test_edge_car_25_hours_new_cap(self):
        assert parking_fee("CAR", 25) == 250_000


class TestProblem36OvernightCap(LotCase):
    def test_positive_cap_per_visit_current_behaviour(self):
        self.lot.check_in(PLATE, "MOTORBIKE", IN)
        assert self.lot.check_out(PLATE, after(48 * 60)) == 30_000

    @pytest.mark.xfail(strict=True, reason="Cách hiểu 'trần theo ngày' chưa được BA/PO chốt")
    def test_positive_cap_per_day_alternative(self):
        self.lot.check_in(PLATE, "MOTORBIKE", IN)
        assert self.lot.check_out(PLATE, after(48 * 60)) == 60_000
