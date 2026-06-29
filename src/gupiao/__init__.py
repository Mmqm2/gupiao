"""A-share technical analysis toolkit."""

from .a_share import is_a_share_code, normalize_a_share_code
from .data_source import fetch_a_share_codes, fetch_daily_bars
from .screener import ScreenResult, screen_a_shares
from .signals import analyze_a_share, analyze_records
from .types import AnalysisResult, Bar

__all__ = [
    "AnalysisResult",
    "ScreenResult",
    "Bar",
    "analyze_a_share",
    "analyze_records",
    "fetch_a_share_codes",
    "fetch_daily_bars",
    "is_a_share_code",
    "normalize_a_share_code",
    "screen_a_shares",
]
