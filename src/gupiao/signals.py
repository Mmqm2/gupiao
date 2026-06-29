"""Generate buy, sell and hold plans from A-share technical indicators."""

from .a_share import normalize_a_share_code
from .data_source import fetch_daily_bars
from .indicators import calculate_indicators
from .types import AnalysisResult, Bar


def _to_bar(record: Bar | dict[str, object]) -> Bar:
    if isinstance(record, Bar):
        return record
    return Bar(
        date=str(record["date"]),
        open=float(record["open"]),
        high=float(record["high"]),
        low=float(record["low"]),
        close=float(record["close"]),
        volume=float(record["volume"]),
    )


def _cross_up(previous_fast: float | None, previous_slow: float | None, current_fast: float | None, current_slow: float | None) -> bool:
    return None not in (previous_fast, previous_slow, current_fast, current_slow) and previous_fast <= previous_slow and current_fast > current_slow


def _cross_down(previous_fast: float | None, previous_slow: float | None, current_fast: float | None, current_slow: float | None) -> bool:
    return None not in (previous_fast, previous_slow, current_fast, current_slow) and previous_fast >= previous_slow and current_fast < current_slow


def analyze_records(code: str, records: list[Bar | dict[str, object]]) -> AnalysisResult:
    """Analyze caller-provided A-share daily bars and return a trading plan."""

    normalized = normalize_a_share_code(code)
    bars = [_to_bar(record) for record in records]
    if len(bars) < 60:
        raise ValueError("至少需要 60 根日线 K 线才能生成相对稳定的技术分析方案")

    indicators = calculate_indicators(bars)
    latest_index = len(bars) - 1
    previous_index = latest_index - 1
    latest = bars[latest_index]
    previous = bars[previous_index]

    buy_score = 0.0
    sell_score = 0.0
    reasons: list[str] = []

    ma5 = indicators["ma5"]
    ma20 = indicators["ma20"]
    dif = indicators["dif"]
    dea = indicators["dea"]
    macd = indicators["macd"]
    rsi6 = indicators["rsi6"]
    rsi14 = indicators["rsi14"]
    kdj_k = indicators["kdj_k"]
    kdj_d = indicators["kdj_d"]
    boll_mid = indicators["boll_mid"]
    boll_lower = indicators["boll_lower"]
    vol_ma5 = indicators["vol_ma5"]

    if _cross_up(ma5[previous_index], ma20[previous_index], ma5[latest_index], ma20[latest_index]):
        buy_score += 2.0
        reasons.append("MA5 上穿 MA20，短线趋势转强")
    if _cross_down(ma5[previous_index], ma20[previous_index], ma5[latest_index], ma20[latest_index]):
        sell_score += 2.0
        reasons.append("MA5 下穿 MA20，短线趋势转弱")

    if ma20[latest_index] is not None and latest.close > ma20[latest_index]:
        buy_score += 1.0
        reasons.append("收盘价站上 MA20，价格处于中短期均线之上")
    if ma20[latest_index] is not None and latest.close < ma20[latest_index]:
        sell_score += 1.0
        reasons.append("收盘价跌破 MA20，中短期趋势承压")

    if _cross_up(dif[previous_index], dea[previous_index], dif[latest_index], dea[latest_index]):
        buy_score += 2.0
        reasons.append("MACD 出现金叉，动能有转强迹象")
    if _cross_down(dif[previous_index], dea[previous_index], dif[latest_index], dea[latest_index]):
        sell_score += 2.0
        reasons.append("MACD 出现死叉，动能有转弱迹象")
    if macd[previous_index] is not None and macd[latest_index] is not None and macd[latest_index] > macd[previous_index] > 0:
        buy_score += 1.0
        reasons.append("MACD 红柱继续放大，多头动能延续")
    if macd[previous_index] is not None and macd[latest_index] is not None and macd[latest_index] < macd[previous_index] < 0:
        sell_score += 1.0
        reasons.append("MACD 绿柱继续放大，空头动能延续")

    if rsi6[previous_index] is not None and rsi6[latest_index] is not None and rsi6[previous_index] < 35 <= rsi6[latest_index]:
        buy_score += 1.0
        reasons.append("RSI6 从低位回升，短线超卖修复")
    if rsi14[latest_index] is not None and rsi14[latest_index] > 75 and latest.close < previous.close:
        sell_score += 1.0
        reasons.append("RSI14 处于高位且价格回落，需警惕超买回撤")

    if _cross_up(kdj_k[previous_index], kdj_d[previous_index], kdj_k[latest_index], kdj_d[latest_index]):
        buy_score += 1.0
        reasons.append("KDJ 出现金叉，短线拐点偏积极")
    if _cross_down(kdj_k[previous_index], kdj_d[previous_index], kdj_k[latest_index], kdj_d[latest_index]):
        sell_score += 1.0
        reasons.append("KDJ 出现死叉，短线拐点偏谨慎")

    if vol_ma5[latest_index] is not None and latest.volume > vol_ma5[latest_index] * 1.2 and latest.close > previous.close:
        buy_score += 1.0
        reasons.append("成交量高于 5 日均量且价格上涨，资金活跃度提升")
    if vol_ma5[latest_index] is not None and latest.volume > vol_ma5[latest_index] * 1.2 and latest.close < previous.close:
        sell_score += 1.0
        reasons.append("放量下跌，短线抛压增加")

    if boll_mid[latest_index] is not None and latest.close < boll_mid[latest_index]:
        sell_score += 0.5
        reasons.append("收盘价位于布林中轨下方，趋势偏弱")
    if boll_lower[latest_index] is not None and latest.close <= boll_lower[latest_index]:
        buy_score += 0.5
        reasons.append("价格接近或触及布林下轨，存在技术修复可能")

    if buy_score >= sell_score + 1.5 and buy_score >= 3:
        action = "buy"
        confidence = min(0.95, 0.5 + buy_score / 12)
    elif sell_score >= buy_score + 1.5 and sell_score >= 3:
        action = "sell"
        confidence = min(0.95, 0.5 + sell_score / 12)
    else:
        action = "hold"
        confidence = max(0.35, 0.55 - abs(buy_score - sell_score) / 20)
        reasons.append("多空信号不够一致，建议等待方向进一步确认")

    recent_lows = [bar.low for bar in bars[-10:]]
    recent_highs = [bar.high for bar in bars[-20:]]
    stop_loss = round(min(recent_lows) * 0.98, 2)
    take_profit = round(latest.close + (latest.close - stop_loss) * 1.8, 2) if action == "buy" else None

    latest_indicators = {name: values[latest_index] for name, values in indicators.items()}
    return AnalysisResult(
        code=normalized,
        action=action,
        confidence=round(confidence, 2),
        latest_close=latest.close,
        reasons=reasons,
        risk_control={"stop_loss": stop_loss, "take_profit": take_profit},
        indicators=latest_indicators,
    )


def analyze_a_share(code: str, limit: int = 180) -> AnalysisResult:
    """Fetch free daily bars for an A-share stock and return a trading plan."""

    return analyze_records(code, fetch_daily_bars(code, limit=limit))
