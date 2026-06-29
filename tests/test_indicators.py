from gupiao.indicators import calculate_indicators
from gupiao.types import Bar


def make_bars(count=80, start=10.0, step=0.1):
    return [
        Bar(
            date=f"2026-01-{index + 1:02d}",
            open=start + index * step,
            high=start + index * step + 0.2,
            low=start + index * step - 0.2,
            close=start + index * step,
            volume=10000 + index * 100,
        )
        for index in range(count)
    ]


def test_moving_average_uses_latest_window():
    indicators = calculate_indicators(make_bars(count=10, start=1, step=1))

    assert indicators["ma5"][-1] == 8.0


def test_rsi_values_stay_in_expected_range():
    indicators = calculate_indicators(make_bars())
    rsi_values = [value for value in indicators["rsi14"] if value is not None]

    assert rsi_values
    assert all(0 <= value <= 100 for value in rsi_values)


def test_bollinger_bands_are_ordered():
    indicators = calculate_indicators(make_bars())

    assert indicators["boll_upper"][-1] > indicators["boll_mid"][-1]
    assert indicators["boll_mid"][-1] > indicators["boll_lower"][-1]
