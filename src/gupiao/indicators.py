"""Technical indicator calculations for daily OHLCV bars."""

from .types import Bar


def _sma(values: list[float], window: int) -> list[float | None]:
    result: list[float | None] = []
    running_sum = 0.0
    for index, value in enumerate(values):
        running_sum += value
        if index >= window:
            running_sum -= values[index - window]
        result.append(running_sum / window if index + 1 >= window else None)
    return result


def _ema(values: list[float], span: int) -> list[float | None]:
    if not values:
        return []
    alpha = 2 / (span + 1)
    result: list[float | None] = []
    current = values[0]
    for value in values:
        current = alpha * value + (1 - alpha) * current
        result.append(current)
    return result


def _rsi(closes: list[float], window: int) -> list[float | None]:
    result: list[float | None] = [None] * len(closes)
    gains: list[float] = []
    losses: list[float] = []
    for index in range(1, len(closes)):
        change = closes[index] - closes[index - 1]
        gains.append(max(change, 0.0))
        losses.append(max(-change, 0.0))
        if index >= window:
            avg_gain = sum(gains[index - window : index]) / window
            avg_loss = sum(losses[index - window : index]) / window
            if avg_loss == 0:
                result[index] = 100.0
            else:
                rs = avg_gain / avg_loss
                result[index] = 100 - 100 / (1 + rs)
    return result


def _rolling_std(values: list[float], window: int) -> list[float | None]:
    result: list[float | None] = []
    for index in range(len(values)):
        if index + 1 < window:
            result.append(None)
            continue
        sample = values[index + 1 - window : index + 1]
        mean = sum(sample) / window
        variance = sum((value - mean) ** 2 for value in sample) / window
        result.append(variance**0.5)
    return result


def calculate_indicators(bars: list[Bar]) -> dict[str, list[float | None]]:
    """Calculate MA, MACD, RSI, KDJ, BOLL and volume indicators."""

    closes = [bar.close for bar in bars]
    highs = [bar.high for bar in bars]
    lows = [bar.low for bar in bars]
    volumes = [bar.volume for bar in bars]

    ma5 = _sma(closes, 5)
    ma10 = _sma(closes, 10)
    ma20 = _sma(closes, 20)
    ma60 = _sma(closes, 60)
    ema12 = _ema(closes, 12)
    ema26 = _ema(closes, 26)
    dif = [fast - slow if fast is not None and slow is not None else None for fast, slow in zip(ema12, ema26)]
    dea_values = _ema([value or 0.0 for value in dif], 9)
    dea = [value if dif[index] is not None else None for index, value in enumerate(dea_values)]
    macd = [2 * (d - e) if d is not None and e is not None else None for d, e in zip(dif, dea)]

    rsi6 = _rsi(closes, 6)
    rsi14 = _rsi(closes, 14)
    boll_mid = ma20
    std20 = _rolling_std(closes, 20)
    boll_upper = [mid + 2 * std if mid is not None and std is not None else None for mid, std in zip(boll_mid, std20)]
    boll_lower = [mid - 2 * std if mid is not None and std is not None else None for mid, std in zip(boll_mid, std20)]

    k_values: list[float | None] = []
    d_values: list[float | None] = []
    j_values: list[float | None] = []
    prev_k = 50.0
    prev_d = 50.0
    for index, close in enumerate(closes):
        if index + 1 < 9:
            k_values.append(None)
            d_values.append(None)
            j_values.append(None)
            continue
        low_n = min(lows[index - 8 : index + 1])
        high_n = max(highs[index - 8 : index + 1])
        rsv = 50.0 if high_n == low_n else (close - low_n) / (high_n - low_n) * 100
        prev_k = 2 / 3 * prev_k + 1 / 3 * rsv
        prev_d = 2 / 3 * prev_d + 1 / 3 * prev_k
        k_values.append(prev_k)
        d_values.append(prev_d)
        j_values.append(3 * prev_k - 2 * prev_d)

    return {
        "ma5": ma5,
        "ma10": ma10,
        "ma20": ma20,
        "ma60": ma60,
        "ema12": ema12,
        "ema26": ema26,
        "dif": dif,
        "dea": dea,
        "macd": macd,
        "rsi6": rsi6,
        "rsi14": rsi14,
        "kdj_k": k_values,
        "kdj_d": d_values,
        "kdj_j": j_values,
        "boll_mid": boll_mid,
        "boll_upper": boll_upper,
        "boll_lower": boll_lower,
        "vol_ma5": _sma(volumes, 5),
        "vol_ma10": _sma(volumes, 10),
    }
