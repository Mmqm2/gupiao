"""Shared data structures for A-share analysis."""

from dataclasses import dataclass, field
from typing import Literal


@dataclass(frozen=True)
class Bar:
    """One daily OHLCV bar sorted by ascending trade date."""

    date: str
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass(frozen=True)
class AnalysisResult:
    """Final trading plan generated from technical indicators."""

    code: str
    action: Literal["buy", "sell", "hold"]
    confidence: float
    latest_close: float
    reasons: list[str]
    risk_control: dict[str, float | None]
    indicators: dict[str, float | None] = field(default_factory=dict)
