"""Unit test cho PHẦN B (REQ-04 khi check-in, REQ-06 đến REQ-12): lớp ParkingLot có state."""
from datetime import datetime, timedelta

import pytest

from parking_app import ParkingLot

IN = datetime(2026, 12, 1, 8, 0)
PLATE = "59A-12345"
OTHER = "51F-67890"
NEW = "30E-11111"


def after(minutes):
    return IN + timedelta(minutes=minutes)


class LotCase:
    """Setup/Teardown dùng chung: mỗi test nhận một bãi xe MỚI, sức chứa 2."""

    def setup_method(self):
        self.lot = ParkingLot(2)

    def teardown_method(self):
        self.lot.inside.clear()


class TestReq04CheckInVehicle(LotCase):
    def test_negative_check_in_unknown_vehicle_raises(self):
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            self.lot.check_in(PLATE, "TRUCK", IN)

    def test_negative_unknown_vehicle_keeps_state(self):
        with pytest.raises(ValueError):
            self.lot.check_in(PLATE, "TRUCK", IN)
        assert self.lot.occupied == 0
        assert self.lot.inside == {}


class TestReq06CanEnter(LotCase):
    def test_positive_valid_new_plate_can_enter(self):
        assert self.lot.can_enter(PLATE)

    @pytest.mark.parametrize("plate", ["59a-12345", "59A-1234"])
    def test_negative_invalid_plate_cannot_enter(self, plate):
        assert not self.lot.can_enter(plate)

    def test_negative_blacklisted_check_in_raises(self):
        self.lot.blacklist.add(PLATE)
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(PLATE, "CAR", IN)

    @pytest.mark.parametrize("debt, expected", [
        (99_999, True), (100_000, False), (100_001, False),
    ])
    def test_edge_debt_around_100000(self, debt, expected):
        self.lot.debts[PLATE] = debt
        assert self.lot.can_enter(PLATE) is expected

    def test_edge_debt_100000_check_in_raises(self):
        self.lot.debts[PLATE] = 100_000
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(PLATE, "CAR", IN)


class TestReq07CheckInSuccess(LotCase):
    def test_positive_vehicle_is_recorded(self):
        self.lot.check_in(PLATE, "CAR", IN)
        assert self.lot.inside == {PLATE: ("CAR", IN)}

    def test_positive_occupied_increases_by_one(self):
        self.lot.check_in(PLATE, "MOTORBIKE", IN)
        assert self.lot.occupied == 1

    def test_edge_last_free_slot_can_be_used(self):
        self.lot.check_in(PLATE, "CAR", IN)
        self.lot.check_in(OTHER, "MOTORBIKE", IN)
        assert self.lot.occupied == self.lot.capacity


class TestReq08LotFull(LotCase):
    def setup_method(self):
        super().setup_method()
        self.lot.check_in(PLATE, "CAR", IN)
        self.lot.check_in(OTHER, "MOTORBIKE", IN)          # bãi đầy 2/2

    def test_negative_full_lot_raises(self):
        with pytest.raises(ValueError, match="LOT_FULL"):
            self.lot.check_in(NEW, "CAR", IN)

    def test_negative_full_lot_keeps_state(self):
        with pytest.raises(ValueError):
            self.lot.check_in(NEW, "CAR", IN)
        assert self.lot.occupied == 2
        assert NEW not in self.lot.inside

    def test_edge_slot_is_reusable_after_check_out(self):
        self.lot.check_out(PLATE, after(30))
        self.lot.check_in(NEW, "CAR", after(30))
        assert self.lot.occupied == 2


class TestReq09AlreadyInside(LotCase):
    def setup_method(self):
        super().setup_method()
        self.lot.check_in(PLATE, "CAR", IN)

    def test_negative_same_plate_raises(self):
        with pytest.raises(ValueError, match="ALREADY_INSIDE"):
            self.lot.check_in(PLATE, "CAR", after(10))

    def test_negative_rejected_check_in_keeps_occupied(self):
        with pytest.raises(ValueError):
            self.lot.check_in(PLATE, "CAR", after(10))
        assert self.lot.occupied == 1
        assert self.lot.inside[PLATE] == ("CAR", IN)

    def test_edge_same_plate_can_enter_again_after_check_out(self):
        self.lot.check_out(PLATE, after(30))
        self.lot.check_in(PLATE, "CAR", after(40))
        assert self.lot.inside[PLATE] == ("CAR", after(40))


class TestReq10CheckOut(LotCase):
    def setup_method(self):
        super().setup_method()
        self.lot.check_in(PLATE, "MOTORBIKE", IN)
        self.lot.check_in(OTHER, "CAR", IN)

    def test_positive_returns_fee(self):
        assert self.lot.check_out(PLATE, after(150)) == 5_000       # 3 giờ xe máy

    def test_positive_removes_vehicle_and_decreases_occupied(self):
        self.lot.check_out(PLATE, after(150))
        assert self.lot.occupied == 1
        assert PLATE not in self.lot.inside

    def test_positive_revenue_is_accumulated(self):
        self.lot.revenue = 10_000                                   # doanh thu cũ
        self.lot.check_out(PLATE, after(150))                       # + 5.000
        self.lot.check_out(OTHER, after(150))                       # + 30.000 (3 giờ ô tô)
        assert self.lot.revenue == 45_000

    @pytest.mark.parametrize("minutes, fee", [(0, 5_000), (240, 5_000), (241, 7_000)])
    def test_edge_fee_around_base_block(self, minutes, fee):
        assert self.lot.check_out(PLATE, after(minutes)) == fee


class TestReq11NotInside(LotCase):
    def test_negative_never_checked_in_raises(self):
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(PLATE, IN)

    def test_negative_second_check_out_raises(self):
        self.lot.check_in(PLATE, "CAR", IN)
        self.lot.check_out(PLATE, after(30))
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(PLATE, after(40))

    def test_negative_rejected_check_out_keeps_state(self):
        self.lot.check_in(PLATE, "CAR", IN)
        with pytest.raises(ValueError):
            self.lot.check_out(OTHER, after(30))
        assert self.lot.occupied == 1
        assert self.lot.revenue == 0


class TestReq12LostTicket(LotCase):
    def setup_method(self):
        super().setup_method()
        self.lot.check_in(PLATE, "MOTORBIKE", IN)

    def test_positive_surcharge_is_added_to_fee(self):
        assert self.lot.check_out(PLATE, after(30), lost_ticket=True) == 55_000

    def test_positive_surcharge_is_added_to_revenue(self):
        self.lot.check_out(PLATE, after(30), lost_ticket=True)
        assert self.lot.revenue == 55_000

    def test_positive_no_surcharge_when_ticket_kept(self):
        assert self.lot.check_out(PLATE, after(30), lost_ticket=False) == 5_000

    def test_edge_surcharge_on_top_of_capped_fee(self):
        fee = self.lot.check_out(PLATE, after(24 * 60 + 1), lost_ticket=True)
        assert fee == 80_000                           # trần 30.000 + phụ thu 50.000
        assert self.lot.revenue == 80_000
