"""
option_price_estimate.py

WHAT IT DOES : Estimates NIFTY put prices during the day (Black-Scholes, volatility = India VIX close x a ratio by
               distance below NIFTY). The ratio is learned from real end-of-day NIFTY weekly put closes, 2022-2024 only,
               and the estimate's error against real closes is measured (2022-2024 and, for information, 2025-26).
WHY NEEDED   : No intraday option prices are saved; docs/BULLISH_95_PLAN.md needs entry premiums.
CHANGE IT    : BUCKETS; the rate. Re-run after a change and keep the error table.
BUILD STAGE  : 5 (Backtester and strategies)
STATUS       : BUILT. An estimate, not real fills.
RUN          : python -I tools/option_price_estimate.py      (prints the ratios and errors)
"""
import json
from functools import lru_cache
from math import erf, exp, log, sqrt
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OPTIONS = ROOT / "data" / "options_end_of_day" / "index_options_daily.csv"
DAILY = ROOT / "data" / "daily_prices" / "index_sector_and_vix"
RATE = 0.065
YEAR_MINUTES = 252 * 375
BUCKETS = (0.0, 0.005, 0.0075, 0.01, 0.015, 0.02, 0.03, 0.05)    # distance below NIFTY, as a share
SAVED_RATIOS = ROOT / "data" / "options_end_of_day" / "estimate_ratios.json"


def _saved(kind: str, learn) -> dict:
    """The learned ratios, saved once: learning reads the whole option file (about 2 minutes each for puts and calls),
    far too slow for the live 15:05 check. Learned again only when the option file, the buckets or the rate change.
    Without the option file (a new PC, data/ not copied): the saved ratios, else none (plain VIX pricing). An
    estimate is only shown, never traded (tools/paper_portfolio.py takes live bid / ask only), so the day goes on."""
    if not OPTIONS.exists():
        try:
            saved = json.loads(SAVED_RATIOS.read_text(encoding="utf-8"))[kind]["ratios"]
            return {int(b): float(r) for b, r in saved.items()}
        except (OSError, ValueError, KeyError):
            return {}
    st = OPTIONS.stat()
    key = f"{kind}|{st.st_size}|{int(st.st_mtime)}|{BUCKETS}|{RATE}|2022-2024"
    try:
        saved = json.loads(SAVED_RATIOS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        saved = {}
    if saved.get(kind, {}).get("key") == key:
        return {int(b): float(r) for b, r in saved[kind]["ratios"].items()}
    learned = learn()[0]
    saved[kind] = {"key": key, "ratios": {str(b): r for b, r in learned.items()}}
    SAVED_RATIOS.write_text(json.dumps(saved, indent=1), encoding="utf-8")
    return learned


def _cdf(x):
    return 0.5 * (1 + erf(x / sqrt(2)))


def bs_put(S, K, T, sigma):
    if T <= 0 or sigma <= 0:
        return max(K - S, 0.0)
    d1 = (log(S / K) + (RATE + sigma * sigma / 2) * T) / (sigma * sqrt(T))
    d2 = d1 - sigma * sqrt(T)
    return K * exp(-RATE * T) * _cdf(-d2) - S * _cdf(-d1)


def implied_vol(price, S, K, T):
    lo, hi = 0.01, 3.0
    if price <= bs_put(S, K, T, lo) or price >= bs_put(S, K, T, hi):
        return np.nan
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if bs_put(S, K, T, mid) < price else (lo, mid)
    return (lo + hi) / 2


def bucket(distance):
    for i in range(len(BUCKETS) - 1):
        if BUCKETS[i] <= distance < BUCKETS[i + 1]:
            return i
    return len(BUCKETS) - 2


@lru_cache(maxsize=1)
def market():
    n = pd.read_csv(DAILY / "NIFTY.csv", parse_dates=["datetime"])
    v = pd.read_csv(DAILY / "INDIA_VIX.csv", parse_dates=["datetime"])
    n["date"], v["date"] = n["datetime"].dt.normalize(), v["datetime"].dt.normalize()
    nifty = n.drop_duplicates("date").set_index("date")["close"]
    vix = v.drop_duplicates("date").set_index("date")["close"].reindex(nifty.index).ffill()
    return nifty, vix


@lru_cache(maxsize=1)
def nifty_puts():
    o = pd.read_csv(OPTIONS, parse_dates=["date", "expiry"],
                    usecols=["date", "symbol", "expiry", "strike", "type", "close", "volume"])
    return o[(o["symbol"] == "NIFTY") & (o["type"] == "PE")].drop(columns=["symbol", "type"])


def trading_days_between(day, expiry):
    """Full trading sessions after `day` up to and including `expiry`."""
    days = market()[0].index
    return int(((days > day) & (days <= expiry)).sum())


def years_left(day, expiry, minute_of_day):
    """minute_of_day: minutes after midnight India time on `day`."""
    today = max(0, 15 * 60 + 30 - minute_of_day)
    return (today + 375 * trading_days_between(day, expiry)) / YEAR_MINUTES


def learn_ratios(first="2022-01-01", last="2024-12-31"):
    nifty, vix = market()
    p = nifty_puts()
    p = p[(p["date"] >= first) & (p["date"] <= last) & (p["volume"] > 0) & (p["close"] >= 0.5)]
    p = p[p["expiry"] > p["date"]]
    p = p.assign(S=p["date"].map(nifty), vix=p["date"].map(vix)).dropna(subset=["S", "vix"])
    p = p.assign(dist=1 - p["strike"] / p["S"])
    p = p[(p["dist"] >= 0) & (p["dist"] < 0.05)]
    p = p.assign(td=[trading_days_between(d, e) for d, e in zip(p["date"], p["expiry"])])
    p = p[(p["td"] >= 1) & (p["td"] <= 5)]
    p = p.assign(T=p["td"] * 375 / YEAR_MINUTES)
    p = p.assign(iv=[implied_vol(c, s, k, t) for c, s, k, t in zip(p["close"], p["S"], p["strike"], p["T"])])
    p = p.dropna(subset=["iv"])
    p = p.assign(b=p["dist"].map(bucket), ratio=p["iv"] / (p["vix"] / 100))
    ratios = p.groupby("b")["ratio"].median().to_dict()
    return {int(b): float(r) for b, r in ratios.items()}, p


RATIOS = None


def ratios():
    global RATIOS
    if RATIOS is None:
        RATIOS = _saved("put", learn_ratios)
    return RATIOS


def estimate_put(S, K, T, vix_close, scale=1.0):
    dist = max(0.0, 1 - K / S)
    r = ratios().get(bucket(dist), 1.0)
    return max(0.05, bs_put(S, K, T, vix_close / 100 * r * scale))


def error_table(first, last):
    nifty, vix = market()
    p = nifty_puts()
    p = p[(p["date"] >= first) & (p["date"] <= last) & (p["volume"] > 0) & (p["close"] >= 0.5) & (p["expiry"] > p["date"])]
    p = p.assign(S=p["date"].map(nifty), vix=p["date"].map(vix)).dropna(subset=["S", "vix"])
    p = p.assign(dist=1 - p["strike"] / p["S"])
    p = p[(p["dist"] >= 0.0) & (p["dist"] < 0.03)]
    p = p.assign(td=[trading_days_between(d, e) for d, e in zip(p["date"], p["expiry"])])
    p = p[(p["td"] >= 1) & (p["td"] <= 5)]
    est = [estimate_put(s, k, td * 375 / YEAR_MINUTES, v) for s, k, td, v in zip(p["S"], p["strike"], p["td"], p["vix"])]
    p = p.assign(est=est, err=np.array(est) - p["close"])
    return p.groupby(p["dist"].map(bucket)).agg(rows=("err", "size"), real_median=("close", "median"),
                                                est_median=("est", "median"), median_error=("err", "median"),
                                                median_abs_error=("err", lambda e: e.abs().median()))



# ---------------------------------------------------------------- call side (added 1 Dec 2026, docs/BEARISH_95_PLAN.md)
def bs_call(S, K, T, sigma):
    if T <= 0 or sigma <= 0:
        return max(S - K, 0.0)
    return bs_put(S, K, T, sigma) + S - K * exp(-RATE * T)      # put-call parity


def implied_vol_call(price, S, K, T):
    lo, hi = 0.01, 3.0
    if price <= bs_call(S, K, T, lo) or price >= bs_call(S, K, T, hi):
        return np.nan
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if bs_call(S, K, T, mid) < price else (lo, mid)
    return (lo + hi) / 2


@lru_cache(maxsize=1)
def nifty_calls():
    o = pd.read_csv(OPTIONS, parse_dates=["date", "expiry"],
                    usecols=["date", "symbol", "expiry", "strike", "type", "close", "volume"])
    return o[(o["symbol"] == "NIFTY") & (o["type"] == "CE")].drop(columns=["symbol", "type"])


def _call_frame(first, last, max_dist):
    nifty, vix = market()
    p = nifty_calls()
    p = p[(p["date"] >= first) & (p["date"] <= last) & (p["volume"] > 0) & (p["close"] >= 0.5) & (p["expiry"] > p["date"])]
    p = p.assign(S=p["date"].map(nifty), vix=p["date"].map(vix)).dropna(subset=["S", "vix"])
    p = p.assign(dist=p["strike"] / p["S"] - 1)
    p = p[(p["dist"] >= 0) & (p["dist"] < max_dist)]
    p = p.assign(td=[trading_days_between(d, e) for d, e in zip(p["date"], p["expiry"])])
    return p[(p["td"] >= 1) & (p["td"] <= 5)]


def learn_call_ratios(first="2022-01-01", last="2024-12-31"):
    p = _call_frame(first, last, 0.05)
    p = p.assign(T=p["td"] * 375 / YEAR_MINUTES)
    p = p.assign(iv=[implied_vol_call(c, s, k, t) for c, s, k, t in zip(p["close"], p["S"], p["strike"], p["T"])])
    p = p.dropna(subset=["iv"])
    p = p.assign(b=p["dist"].map(bucket), ratio=p["iv"] / (p["vix"] / 100))
    return {int(b): float(r) for b, r in p.groupby("b")["ratio"].median().items()}, p


CALL_RATIOS = None


def call_ratios():
    global CALL_RATIOS
    if CALL_RATIOS is None:
        CALL_RATIOS = _saved("call", learn_call_ratios)
    return CALL_RATIOS


def estimate_call(S, K, T, vix_close, scale=1.0):
    dist = max(0.0, K / S - 1)
    r = call_ratios().get(bucket(dist), 1.0)
    return max(0.05, bs_call(S, K, T, vix_close / 100 * r * scale))


def call_error_table(first, last):
    p = _call_frame(first, last, 0.04)
    est = [estimate_call(s, k, td * 375 / YEAR_MINUTES, v) for s, k, td, v in zip(p["S"], p["strike"], p["td"], p["vix"])]
    p = p.assign(est=est, err=np.array(est) - p["close"])
    return p.groupby(p["dist"].map(bucket)).agg(rows=("err", "size"), real_median=("close", "median"),
                                                est_median=("est", "median"), median_error=("err", "median"),
                                                median_abs_error=("err", lambda e: e.abs().median()))

if __name__ == "__main__":
    r, _ = learn_ratios()
    print("ratios (implied vol / VIX) by distance bucket:", {BUCKETS[b]: round(v, 3) for b, v in r.items()})
    print("2022-2024 error\n", error_table("2022-01-01", "2024-12-31").round(2))
    print("2025-26 error (information only)\n", error_table("2025-01-01", "2026-12-31").round(2))
