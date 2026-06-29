"""Online A-share screening utilities."""

from dataclasses import dataclass
from typing import Literal

from .data_source import fetch_a_share_codes
from .signals import analyze_a_share
from .types import AnalysisResult


@dataclass(frozen=True)
class ScreenResult:
    """Grouped daily screening results."""

    buy: list[AnalysisResult]
    sell: list[AnalysisResult]
    hold: list[AnalysisResult]
    skipped: dict[str, str]


def screen_a_shares(
    action: Literal["all", "buy", "sell", "hold"] = "all",
    max_codes: int | None = None,
    max_results: int = 20,
    bar_limit: int = 180,
    codes: list[str] | None = None,
) -> ScreenResult:
    """Screen online A-share daily data and return grouped trading plans.

    By default the stock pool comes from Eastmoney's free public stock-list
    endpoint, then each code is analyzed with the free daily K-line endpoint.
    """

    if max_results <= 0:
        raise ValueError("max_results 必须大于 0")
    if bar_limit < 60:
        raise ValueError("bar_limit 至少需要 60")

    stock_codes = codes if codes is not None else fetch_a_share_codes()
    if max_codes is not None:
        stock_codes = stock_codes[:max_codes]

    grouped: dict[str, list[AnalysisResult]] = {"buy": [], "sell": [], "hold": []}
    skipped: dict[str, str] = {}

    for code in stock_codes:
        try:
            result = analyze_a_share(code, limit=bar_limit)
        except Exception as exc:
            skipped[code] = str(exc)
            continue
        grouped[result.action].append(result)

    for results in grouped.values():
        results.sort(key=lambda item: item.confidence, reverse=True)
        del results[max_results:]

    if action != "all":
        for key in list(grouped):
            if key != action:
                grouped[key] = []

    return ScreenResult(
        buy=grouped["buy"],
        sell=grouped["sell"],
        hold=grouped["hold"],
        skipped=skipped,
    )
