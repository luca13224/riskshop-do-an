"""Quét ngưỡng (simulator/sweep.py): dời ngưỡng đúng, không đụng phần điểm tin cậy, kẹp trong 0–101."""

from app.modules.risk.seed import POLICIES
from app.modules.risk.models import PLACE_ORDER
from app.modules.risk.service import decide
from simulator.sweep import _lower, shift_thresholds


def test_shift_moves_every_score_threshold_but_not_trust():
    base = POLICIES[PLACE_ORDER]
    shifted = shift_thresholds(base, 5)
    assert shifted["voucher"] == {"restrict": 55, "open_case": 85}
    assert shifted["cod"] == {"restrict": 45, "review": 75, "block": 95}
    assert shifted["trust"] == base["trust"]
    assert base["cod"]["restrict"] == 40  # không sửa đè cấu hình gốc


def test_shift_is_clamped():
    shifted = shift_thresholds(POLICIES[PLACE_ORDER], 101)
    assert shifted["cod"]["block"] == 101 and shifted["voucher"]["restrict"] == 101
    assert shift_thresholds(POLICIES[PLACE_ORDER], -60)["cod"]["restrict"] == 0


def test_offset_zero_gives_same_decision_as_engine():
    th = POLICIES[PLACE_ORDER]
    scores, strong = {"voucher": 0, "cod": 40}, {"cod": 0}
    assert decide(PLACE_ORDER, scores, strong, th) == decide(PLACE_ORDER, scores, strong, shift_thresholds(th, 0))
    # COD 40 điểm: ở ngưỡng gốc thì ẩn COD, dời +5 thì cho qua
    assert decide(PLACE_ORDER, scores, strong, shift_thresholds(th, 5))[0] == "ALLOW"
    assert decide(PLACE_ORDER, scores, strong, th)[0] == "ALLOW_WITH_RESTRICTION"


def test_lower_min_trust():
    assert _lower(50, 20) == 30 and _lower(10, 30) == 0
    assert _lower(None, 10) is None and _lower(50, None) is None
