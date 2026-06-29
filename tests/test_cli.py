import csv

from gupiao.cli import main


def write_bars(path, count=90):
    with open(path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=["date", "open", "high", "low", "close", "volume"])
        writer.writeheader()
        price = 10.0
        for index in range(count):
            price += 0.08 if index < count - 5 else 0.25
            writer.writerow(
                {
                    "date": f"2026-04-{index + 1:02d}",
                    "open": price - 0.03,
                    "high": price + 0.12,
                    "low": price - 0.12,
                    "close": price,
                    "volume": 10000 + (4000 if index >= count - 3 else 0),
                }
            )


def test_cli_outputs_text_from_csv(tmp_path, capsys):
    csv_path = tmp_path / "daily.csv"
    write_bars(csv_path)

    exit_code = main(["600000", "--csv", str(csv_path)])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "股票代码: SH600000" in output
    assert "操作建议:" in output


def test_cli_outputs_json_from_csv(tmp_path, capsys):
    csv_path = tmp_path / "daily.csv"
    write_bars(csv_path)

    exit_code = main(["000001", "--csv", str(csv_path), "--json"])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert '"code": "SZ000001"' in output
    assert '"action"' in output


def test_cli_screens_online_with_mocked_data(monkeypatch, capsys):
    def fake_screen_a_shares(action="all", max_codes=None, max_results=20, bar_limit=180):
        from gupiao.screener import ScreenResult
        from gupiao.types import AnalysisResult

        buy = AnalysisResult(
            code="SH600000",
            action="buy",
            confidence=0.82,
            latest_close=10.5,
            reasons=["测试买入理由"],
            risk_control={"stop_loss": 9.8, "take_profit": 11.7},
        )
        sell = AnalysisResult(
            code="SZ000001",
            action="sell",
            confidence=0.78,
            latest_close=8.2,
            reasons=["测试卖出理由"],
            risk_control={"stop_loss": 8.8, "take_profit": None},
        )
        return ScreenResult(buy=[buy], sell=[sell], hold=[], skipped={})

    monkeypatch.setattr("gupiao.cli.screen_a_shares", fake_screen_a_shares)

    exit_code = main(["--screen", "--max-codes", "2"])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "买入候选:" in output
    assert "SH600000" in output
    assert "卖出候选:" in output
    assert "SZ000001" in output
