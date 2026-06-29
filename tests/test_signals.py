import pytest

from gupiao import analyze_records, is_a_share_code
from gupiao.types import Bar


def trend_bars(direction="up", count=90):
    bars = []
    price = 10.0
    for index in range(count):
        if direction == "up":
            price += 0.08 if index < count - 5 else 0.25
        elif direction == "down":
            price -= 0.06 if index < count - 5 else 0.28
        else:
            price += 0.05 if index % 2 == 0 else -0.05
        bars.append(
            Bar(
                date=f"2026-03-{index + 1:02d}",
                open=price - 0.03,
                high=price + 0.12,
                low=price - 0.12,
                close=price,
                volume=10000 + (4000 if index >= count - 3 else 0),
            )
        )
    return bars


def test_a_share_code_validation():
    assert is_a_share_code("600000")
    assert is_a_share_code("SZ000001")
    assert not is_a_share_code("US.AAPL")


def test_uptrend_generates_non_sell_plan():
    result = analyze_records("600000", trend_bars("up"))

    assert result.action in {"buy", "hold"}
    assert result.code == "SH600000"
    assert result.reasons


def test_downtrend_generates_non_buy_plan():
    result = analyze_records("000001", trend_bars("down"))

    assert result.action in {"sell", "hold"}
    assert result.code == "SZ000001"
    assert result.risk_control["stop_loss"] is not None


def test_invalid_code_is_rejected():
    with pytest.raises(ValueError):
        analyze_records("AAPL", trend_bars("up"))
