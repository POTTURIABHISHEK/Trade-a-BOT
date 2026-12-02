"""A paper trade end to end, as a real trade would go (tools/live_paper_day.py + tools/paper_portfolio.py):
live bid / ask with a full lot, order ticket hedge first, marked at the close, holidays and missed days do not stop
the day. Made-up Kotak replies only; no network."""
import json
import math
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "src"), str(ROOT / "research_fno"), str(Path(__file__).parent)]

import live_day_check as live  # noqa: E402
import live_paper_day as lpd  # noqa: E402
import paper_portfolio as pp  # noqa: E402
import test_live_paper_day as base  # noqa: E402
from abhi_trader.sources import kotak_history as kotak  # noqa: E402
from abhi_trader.sources.market_history import SourceError  # noqa: E402

places = base.places                                   # the same made-up price history (closes to 30 Nov 2026)
EXPIRIES = (date(2026, 12, 1), date(2026, 12, 8), date(2026, 12, 15), date(2026, 12, 22))


def fo_file():
    lines, by_id, n = ["pSymbol,pInstType,pSymbolName,pTrdSymbol,pOptionType,lExpiryDate ,dStrikePrice;"], {}, 1000
    for expiry in EXPIRIES:
        secs = int((datetime(expiry.year, expiry.month, expiry.day, 10, 0, tzinfo=timezone.utc)
                    - datetime(1980, 1, 1, tzinfo=timezone.utc)).total_seconds())
        for strike in range(17000, 23050, 50):
            for t in ("PE", "CE"):
                n += 1
                lines.append(f"{n},OPTIDX,NIFTY,NIFTYX{strike}{t},{t},{secs},{strike * 100}")
                by_id[str(n)] = (expiry.isoformat(), float(strike), t)
    return "\n".join(lines).encode(), by_id


FO, BY_ID = fo_file()


class Market(base.Day):
    """The made-up day, with every weekly expiry listed, a chosen previous close and a chosen lot size on offer."""

    def __init__(self, move, start, prev=base.PREVIOUS, size=650):
        super().__init__(move, start)
        self.prev, self.size, self.day = prev, size, start.date().isoformat()

    def nifty(self):
        return self.prev * (1 + self.move / 100)

    def nse(self, url, headers, timeout):
        assert "Authorization" not in headers and "nseindia" not in url
        if not (url.startswith("https://lapi.kotaksecurities.com/") and self.day in url):
            return 404, b""
        return (200, base.CM) if url.endswith("nse_cm.csv") else (200, FO)

    def kotak(self, url, headers, timeout):
        assert headers["Authorization"] == base.KEY and url.startswith(lpd.fno.QUOTES_ADDRESS)
        if "Nifty%2050" in url:
            n = self.nifty()
            return 200, json.dumps([{"ltp": f"{n:.2f}", "ohlc": {"open": self.prev, "high": max(n, self.prev) + 5,
                                                                "low": min(n, self.prev) - 5, "close": self.prev}}]).encode()
        if "INDIA%20VIX" in url:
            return 200, json.dumps([{"ltp": "14.00", "ohlc": {"open": 14, "high": 14, "low": 14, "close": 15}}]).encode()
        if "nse_cm|" in url:
            return 200, json.dumps([{"ltp": "1500.00"}]).encode()
        _, strike, side = BY_ID[url.split("nse_fo|")[1].split("/")[0]]
        away = abs(strike - self.nifty()) / self.nifty()
        mid = max(0.5, 120 * math.exp(-away * 60))         # far strikes still have a bid, as in the real market
        depth = {"buy": [{"price": mid - 0.5, "quantity": self.size}],
                 "sell": [{"price": mid + 0.5, "quantity": self.size}]}
        return 200, json.dumps([{"ltp": f"{mid:.2f}", "depth": depth}]).encode()


def run(places, market, ask=None):
    said = []
    out = lpd.run_day(kotak.ConsumerKey(base.KEY), places, send=market.kotak, nse_send=market.nse, clock=market.clock,
                      sleep=market.sleep, say=said.append, news_send=lambda url: (200, base.NEWS), ask=ask)
    return out, "\n".join(said)


def at(d, h=9, m=50):
    return datetime(2026, 12, d, h, m, tzinfo=live.INDIA)


def test_a_paper_trade_goes_like_a_real_one(places):
    out, text = run(places, Market(-1.2, at(1)))                 # expiry day after an up day: trade I fits
    assert [(r["card"], r["price_source"]) for r in out["saved"]] == [(base.AFTER_UP[0], "typed real")]
    [t] = out["portfolio"]
    assert (t["trade"], t["decision"], t["expiry"]) == ("I", "taken", "2026-12-15")
    assert "ORDER TICKET (paper)" in text and "BUY  65 NIFTY 15DEC26" in text and "(hedge first)" in text
    assert text.index("1. BUY") < text.index("2. SELL")                                   # hedge before the sale
    assert "ACCOUNT (paper): capital Rs 150,000" in text
    [m] = live.read_rows(pp.mtm_file(places))                     # marked at the close at its real cost to close
    assert m["id"] == t["id"] and float(m["cost_to_close"]) > 0
    assert "Open spreads marked at the close: 1 of 1." in text
    assert "open (marked" in pp.page_section(places)


def test_a_thin_quote_is_not_a_fill(places):
    out, text = run(places, Market(-1.2, at(1), size=50))        # less than one lot (65) on offer
    assert [r["price_source"] for r in out["saved"]] == ["estimate"]
    assert [(t["decision"], "real order could not be placed" in t["reason"]) for t in out["portfolio"]] == [
        ("skipped", True)]
    assert "less than one lot (65)" in text


def test_a_market_holiday_does_not_stop_the_day(places):
    run(places, Market(-1.2, at(1)))                             # 1 Dec runs and saves its prices at 15:46
    close_1_dec = live.history(places)[-1]["close"]
    out, text = run(places, Market(0.3, at(3), prev=close_1_dec))  # 2 Dec closed: Kotak's previous close = 1 Dec
    assert "Market holiday(s) found and recorded: 2026-12-02" in text and "Day done." in text
    assert live.holidays(places) == {date(2026, 12, 2)}


def test_a_missed_trading_day_is_typed_in_the_window(places):
    run(places, Market(-1.2, at(1)))
    with pytest.raises(SourceError, match="Type 2026-12-02"):    # no window to ask: stops, as before
        run(places, Market(0.3, at(3), prev=19900.0))
    answers = iter(["", "19850", "19950", "19800", "", ""])      # 2 Dec traded; close and VIX from Kotak (Enter)
    out, text = run(places, Market(0.3, at(3), prev=19900.0), ask=lambda q: next(answers))
    day2 = next(b for b in live.history(places) if b["day"] == "2026-12-02")
    assert (day2["close"], day2["vix"]) == (19900.0, 15.0) and "Saved 2026-12-02." in text
