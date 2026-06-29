"""A-share stock-code validation and normalization."""

import re

_PREFIXED_CODE = re.compile(r"^(?P<prefix>SH|SZ|BJ)(?P<code>\d{6})$", re.IGNORECASE)
_PLAIN_CODE = re.compile(r"^\d{6}$")


def _market_for_plain_code(code: str) -> str | None:
    if code.startswith(("600", "601", "603", "605", "688", "689")):
        return "SH"
    if code.startswith(("000", "001", "002", "003", "300", "301")):
        return "SZ"
    if code.startswith(("43", "82", "83", "87", "88", "92")):
        return "BJ"
    return None


def normalize_a_share_code(code: str) -> str:
    """Return an upper-case exchange-prefixed A-share code such as ``SH600000``."""

    cleaned = code.strip().upper().replace(".", "")
    match = _PREFIXED_CODE.match(cleaned)
    if match:
        prefix = match.group("prefix").upper()
        plain = match.group("code")
        expected = _market_for_plain_code(plain)
        if expected != prefix:
            raise ValueError(f"股票代码 {code!r} 的交易所前缀与 A 股代码段不匹配")
        return f"{prefix}{plain}"

    if _PLAIN_CODE.match(cleaned):
        market = _market_for_plain_code(cleaned)
        if market is not None:
            return f"{market}{cleaned}"

    raise ValueError(f"仅支持 A 股股票代码，收到: {code!r}")


def is_a_share_code(code: str) -> bool:
    """Return whether *code* is recognized as a supported A-share code."""

    try:
        normalize_a_share_code(code)
    except ValueError:
        return False
    return True
