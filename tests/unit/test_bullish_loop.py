"""Bullish loop pieces: option pricing sanity, charges, and holiday-expiry settlement."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "backtesting")]
import option_price_estimate as ope     # noqa: E402


def test_put_price_behaves():
    deep = ope.bs_put(25000, 24000, 2 / 252, 0.15)
    near = ope.bs_put(25000, 24900, 2 / 252, 0.15)
    assert 0 <= deep < near < 200
    assert ope.bs_put(25000, 26000, 0, 0.15) == 1000            # at expiry: value inside the strike
    assert abs(ope.implied_vol(near, 25000, 24900, 2 / 252) - 0.15) < 1e-4


def test_buckets_cover_all_distances():
    assert ope.bucket(0.0) == 0 and ope.bucket(0.012) == 3 and ope.bucket(0.2) == len(ope.BUCKETS) - 2


def test_option_order_charges():
    bl = pytest.importorskip("bullish_loop", reason="research/ is not on this PC")
    sell, buy = bl.option_order(10.0, "sell"), bl.option_order(10.0, "buy")
    assert sell > buy > 11.8                                       # Rs 10 + GST at least; STT only on the sell
    assert abs((sell - buy) - (650 * 0.001 - 650 * 0.00003)) < 1e-9
