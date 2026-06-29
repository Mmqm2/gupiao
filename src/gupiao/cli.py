"""Command line interface for A-share technical analysis."""

import argparse
import csv
import json
import sys
from dataclasses import asdict
from typing import Sequence

from .screener import screen_a_shares
from .signals import analyze_a_share, analyze_records
from .types import AnalysisResult, Bar


def _load_csv(path: str) -> list[Bar]:
    bars: list[Bar] = []
    with open(path, newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        required_fields = {"date", "open", "high", "low", "close", "volume"}
        missing_fields = required_fields - set(reader.fieldnames or [])
        if missing_fields:
            missing = ", ".join(sorted(missing_fields))
            raise ValueError(f"CSV 缺少必要字段: {missing}")
        for row in reader:
            bars.append(
                Bar(
                    date=row["date"],
                    open=float(row["open"]),
                    high=float(row["high"]),
                    low=float(row["low"]),
                    close=float(row["close"]),
                    volume=float(row["volume"]),
                )
            )
    return bars


def _format_text(result: AnalysisResult) -> str:
    payload = asdict(result)
    reasons = "\n".join(f"  - {reason}" for reason in payload["reasons"])
    risk_control = payload["risk_control"]
    indicators = payload["indicators"]
    indicator_lines = "\n".join(
        f"  - {name}: {value:.4f}" if isinstance(value, float) else f"  - {name}: {value}"
        for name, value in indicators.items()
    )
    return "\n".join(
        [
            f"股票代码: {payload['code']}",
            f"操作建议: {payload['action']}",
            f"置信度: {payload['confidence']}",
            f"最新收盘价: {payload['latest_close']}",
            "触发理由:",
            reasons,
            "风控参考:",
            f"  - 止损位: {risk_control['stop_loss']}",
            f"  - 止盈位: {risk_control['take_profit']}",
            "最新指标:",
            indicator_lines,
        ]
    )


def _format_screen_section(title: str, results: list[dict[str, object]]) -> list[str]:
    lines = [title]
    if not results:
        lines.append("  暂无")
        return lines
    for index, result in enumerate(results, start=1):
        reasons = result.get("reasons") or []
        first_reason = reasons[0] if reasons else "无触发理由"
        risk_control = result["risk_control"]
        lines.append(
            f"  {index}. {result['code']} | {result['action']} | 置信度 {result['confidence']} | "
            f"收盘 {result['latest_close']} | 止损 {risk_control['stop_loss']} | {first_reason}"
        )
    return lines


def _format_screen(result: object) -> str:
    payload = asdict(result)
    lines: list[str] = []
    lines.extend(_format_screen_section("买入候选:", payload["buy"]))
    lines.extend(_format_screen_section("卖出候选:", payload["sell"]))
    lines.extend(_format_screen_section("观望候选:", payload["hold"]))
    lines.append(f"跳过数量: {len(payload['skipped'])}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="A 股技术指标分析 CLI")
    parser.add_argument("code", nargs="?", help="A 股代码，例如 600000、000001、SZ300750；筛选模式不需要填写")
    parser.add_argument("--screen", action="store_true", help="线上拉取 A 股股票池并筛选买入/卖出候选")
    parser.add_argument("--action", choices=["all", "buy", "sell", "hold"], default="all", help="筛选输出类型，默认 all")
    parser.add_argument("--max-codes", type=int, help="最多扫描多少只股票；不传则扫描线上股票池全部代码")
    parser.add_argument("--max-results", type=int, default=20, help="每类最多输出多少条结果，默认 20")
    parser.add_argument("--csv", dest="csv_path", help="可选：本地 OHLCV CSV 文件路径；不传则使用免费行情源")
    parser.add_argument("--limit", type=int, default=180, help="免费行情源拉取日线数量，默认 180")
    parser.add_argument("--json", action="store_true", help="以 JSON 格式输出分析结果")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.screen:
        try:
            screen_result = screen_a_shares(
                action=args.action,
                max_codes=args.max_codes,
                max_results=args.max_results,
                bar_limit=args.limit,
            )
        except Exception as exc:
            print(f"线上筛选失败: {exc}", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(asdict(screen_result), ensure_ascii=False, indent=2))
        else:
            print(_format_screen(screen_result))
        return 0

    if not args.code:
        parser.error("请填写 A 股代码，或使用 --screen 进行线上筛选")

    try:
        if args.csv_path:
            result = analyze_records(args.code, _load_csv(args.csv_path))
        else:
            result = analyze_a_share(args.code, limit=args.limit)
    except Exception as exc:
        print(f"分析失败: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(asdict(result), ensure_ascii=False, indent=2))
    else:
        print(_format_text(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
