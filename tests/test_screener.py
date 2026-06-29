from gupiao.screener import screen_a_shares
from gupiao.types import AnalysisResult


def test_screen_a_shares_groups_and_sorts_results(monkeypatch):
    results = {
        "600000": AnalysisResult("SH600000", "buy", 0.7, 10.0, ["低置信买入"], {"stop_loss": 9.5, "take_profit": 11.0}),
        "000001": AnalysisResult("SZ000001", "buy", 0.9, 12.0, ["高置信买入"], {"stop_loss": 11.0, "take_profit": 14.0}),
        "300750": AnalysisResult("SZ300750", "sell", 0.8, 20.0, ["卖出"], {"stop_loss": 19.0, "take_profit": None}),
    }

    def fake_analyze_a_share(code, limit=180):
        return results[code]

    monkeypatch.setattr("gupiao.screener.analyze_a_share", fake_analyze_a_share)

    result = screen_a_shares(codes=["600000", "000001", "300750"], max_results=1)

    assert [item.code for item in result.buy] == ["SZ000001"]
    assert [item.code for item in result.sell] == ["SZ300750"]
    assert result.skipped == {}


def test_screen_a_shares_records_skipped_codes(monkeypatch):
    def fake_analyze_a_share(code, limit=180):
        raise ValueError("no data")

    monkeypatch.setattr("gupiao.screener.analyze_a_share", fake_analyze_a_share)

    result = screen_a_shares(codes=["600000"], max_results=5)

    assert result.buy == []
    assert result.skipped == {"600000": "no data"}
