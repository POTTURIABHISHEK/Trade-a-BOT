"""Bearish loop pieces: call pricing sanity, put-call parity, and short-share exits."""
import sys
from pathlib import Path

import pytest

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "backtesting")]
import option_price_estimate as ope     # noqa: E402


def test_call_price_behaves():
    far = ope.bs_call(25000, 26000, 2 / 252, 0.15)
    near = ope.bs_call(25000, 25100, 2 / 252, 0.15)
    assert 0 <= far < near < 200
    assert ope.bs_call(26000, 25000, 0, 0.15) == 1000           # at expiry: value above the strike
    assert abs(ope.implied_vol_call(near, 25000, 25100, 2 / 252) - 0.15) < 1e-4


def test_put_call_parity():
    S, K, T, v = 25000, 25200, 3 / 252, 0.14
    from math import exp
    assert abs(ope.bs_call(S, K, T, v) - ope.bs_put(S, K, T, v) - (S - K * exp(-ope.RATE * T))) < 1e-6


def _bars(rows):
    return pd.DataFrame(rows, columns=["start", "open", "high", "low", "close"])


def test_short_hits_target_and_stop():
    br = pytest.importorskip("bearish_loop", reason="research/ is not on this PC")
    g = _bars([("12:45", 100, 100, 100, 100), ("13:00", 100, 100.1, 99.4, 99.5), ("15:15", 99, 99, 99, 99)])
    win, _ = br.short_result(g, "12:45", 0.5, 1.0)
    assert win > 0                                                  # fell 0.5% -> target
    g = _bars([("12:45", 100, 100, 100, 100), ("13:00", 100, 101.2, 99.4, 101), ("15:15", 101, 101, 101, 101)])
    loss, _ = br.short_result(g, "12:45", 0.5, 1.0)
    assert loss < 0                                                 # same bar touches both: stop counted first


def test_break_entry_waits_for_new_low():
    bsl = pytest.importorskip("bearish_share_loop", reason="research/ is not on this PC")
    from types import SimpleNamespace
    g = _bars([("12:30", 100, 100, 99, 99.5), ("12:45", 99.5, 99.8, 99.2, 99.4),
               ("13:00", 99.4, 99.6, 99.1, 99.3), ("13:15", 99.3, 99.3, 98.8, 98.9)])
    c = SimpleNamespace(date="d", cp="13:00")
    g2, start, price = bsl.entry_on_break(c, {"S": {"d": g}}, "S")
    assert start == "13:15" and price == 99.0                     # sold where the 99.0 low broke, not before
