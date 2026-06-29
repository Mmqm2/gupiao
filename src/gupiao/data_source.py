"""Free daily-bar data source for A shares."""

import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .a_share import normalize_a_share_code
from .types import Bar

_EASTMONEY_KLINE_URL = "https://push2his.eastmoney.com/api/qt/stock/kline/get"
_EASTMONEY_CLIST_URL = "https://push2.eastmoney.com/api/qt/clist/get"
_EASTMONEY_SECID_PREFIX = {"SH": "1", "SZ": "0", "BJ": "0"}


def _eastmoney_secid(normalized_code: str) -> str:
    market = normalized_code[:2]
    plain = normalized_code[2:]
    return f"{_EASTMONEY_SECID_PREFIX[market]}.{plain}"


def fetch_daily_bars(code: str, limit: int = 180) -> list[Bar]:
    """Fetch daily A-share bars from Eastmoney's free public K-line endpoint.

    The source is free and convenient for research use, but it is not an official
    stability contract. Callers should cache results and validate data before any
    production or trading workflow.
    """

    if limit <= 0:
        raise ValueError("limit 必须大于 0")

    normalized = normalize_a_share_code(code)
    params = {
        "secid": _eastmoney_secid(normalized),
        "fields1": "f1,f2,f3,f4,f5,f6",
        "fields2": "f51,f52,f53,f54,f55,f56,f57",
        "klt": "101",
        "fqt": "1",
        "beg": "0",
        "end": "20500101",
        "lmt": str(limit),
    }
    url = f"{_EASTMONEY_KLINE_URL}?{urlencode(params)}"
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=10) as response:
        payload = json.loads(response.read().decode("utf-8"))

    klines = payload.get("data", {}).get("klines")
    if not klines:
        raise ValueError(f"未获取到 {normalized} 的日线行情数据")

    bars: list[Bar] = []
    for row in klines:
        date, open_, close, high, low, volume, _amount = row.split(",")[:7]
        bars.append(
            Bar(
                date=date,
                open=float(open_),
                high=float(high),
                low=float(low),
                close=float(close),
                volume=float(volume),
            )
        )
    return bars


def fetch_a_share_codes(page_size: int = 5000) -> list[str]:
    """Fetch A-share stock codes from Eastmoney's free public stock-list endpoint."""

    if page_size <= 0:
        raise ValueError("page_size 必须大于 0")

    params = {
        "pn": "1",
        "pz": str(page_size),
        "po": "1",
        "np": "1",
        "ut": "bd1d9ddb04089700cf9c27f6f7426281",
        "fltt": "2",
        "invt": "2",
        "fid": "f3",
        "fs": "m:0+t:6,m:0+t:80,m:1+t:2,m:1+t:23,m:0+t:81+s:2048",
        "fields": "f12",
    }
    url = f"{_EASTMONEY_CLIST_URL}?{urlencode(params)}"
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=10) as response:
        payload = json.loads(response.read().decode("utf-8"))

    rows = payload.get("data", {}).get("diff")
    if not rows:
        raise ValueError("未获取到 A 股股票池")

    codes = []
    for row in rows:
        code = str(row.get("f12", ""))
        try:
            codes.append(normalize_a_share_code(code))
        except ValueError:
            continue
    return codes
