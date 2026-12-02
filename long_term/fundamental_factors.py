"""
fundamental_factors.py

WHAT IT DOES : Reads a share's saved yearly results and shareholding files and works out the 10 fundamental
               factors (sales and profit growth, return on equity, debt, margin trend, cash quality, interest cover,
               promoter holding, pledge, valuation against its own history), each with its side and the reason.
WHY NEEDED   : The long-term deciding factors include the company's business, not only its price.
CHANGE IT    : only by changing docs/LONG_TERM_FACTORS_PLAN.md section 3 first.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT, tested with made-up files. No source is chosen yet, so every real share is "not known".

Only rows filed on or before the as-of day are used, so a test never sees a result before it was public.
"""
import csv
from datetime import date
from pathlib import Path
from statistics import median

from technical_factors import AGAINST, NEUTRAL, NOT_KNOWN, SUPPORTS, factor, pct

GROUP = "fundamental"
NAMES = {
    "sales3": "Sales growth (3 years)", "profit3": "Profit growth (3 years)", "roe": "Return on equity",
    "debt": "Debt to equity", "margin": "Operating margin trend", "cash": "Cash from operations against profit",
    "interestCover": "Interest cover", "promoter": "Promoter holding change", "pledge": "Promoter shares pledged",
    "valuation": "P/E against its own history",
}
NO_FILE = "no results file saved for this share (a permitted source is not chosen yet)"
YEAR_FIELDS = ("sales", "operating_profit", "interest", "net_profit", "eps", "equity", "total_debt",
               "cash_from_operations")


def _num(text):
    try:
        return float(str(text).replace(",", "").strip())
    except (TypeError, ValueError):
        return None


def _day(text):
    try:
        return date.fromisoformat(str(text).strip()[:10])
    except ValueError:
        return None


def read_years(path: Path, as_of: date) -> list:
    """Yearly rows filed on or before as_of, oldest first. Each: dict with year_end, filed_on, numbers, financial."""
    if not path.is_file():
        return []
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        for raw in csv.DictReader(handle):
            end, filed = _day(raw.get("year_end")), _day(raw.get("filed_on"))
            if end is None or filed is None or filed > as_of:
                continue
            row = {"year_end": end, "filed_on": filed, "source": (raw.get("source") or "").strip(),
                   "financial": (raw.get("financial") or "").strip().lower() in ("yes", "y", "true", "1")}
            row.update({k: _num(raw.get(k)) for k in YEAR_FIELDS})
            rows.append(row)
    rows.sort(key=lambda r: r["year_end"])
    return list({r["year_end"]: r for r in rows}.values())           # a refiled year: the last filing wins


def read_holding(path: Path, as_of: date) -> list:
    if not path.is_file():
        return []
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        for raw in csv.DictReader(handle):
            end, filed = _day(raw.get("quarter_end")), _day(raw.get("filed_on"))
            if end is None or filed is None or filed > as_of:
                continue
            rows.append({"quarter_end": end, "filed_on": filed, "promoter_pct": _num(raw.get("promoter_pct")),
                         "pledged_pct": _num(raw.get("pledged_pct")), "source": (raw.get("source") or "").strip()})
    rows.sort(key=lambda r: r["quarter_end"])
    return list({r["quarter_end"]: r for r in rows}.values())


def _unknown(key: str, why: str) -> dict:
    return factor(key, NAMES[key], None, NOT_KNOWN, why, group=GROUP, source="")


def _f(key, value, side, why, shown, src) -> dict:
    return factor(key, NAMES[key], value, side, why, shown, group=GROUP, source=src)


def _rate(new, old, years: int):
    if new is None or old is None or old <= 0 or new <= 0:
        return None
    return (new / old) ** (1 / years) - 1


def _src(row) -> str:
    return f"{row['source'] or 'saved results'}, year to {row['year_end']}, filed {row['filed_on']}"


def growth(years: list, key: str, field: str) -> dict:
    if len(years) < 4:
        return _unknown(key, "fewer than 4 yearly results saved")
    new, old = years[-1], years[-4]
    if new[field] is None or old[field] is None:
        return _unknown(key, f"{field.replace('_', ' ')} missing in a year needed")
    if field == "net_profit" and new[field] < 0:
        return _f(key, None, AGAINST, f"a loss in the latest year ({new[field]:,.0f})", "loss", _src(new))
    x = _rate(new[field], old[field], 3)
    if x is None:
        return _unknown(key, "a loss or zero in the year 3 years before, so no yearly rate")
    s = SUPPORTS if x >= 0.10 else AGAINST if x < 0 else NEUTRAL
    return _f(key, round(x, 5), s, f"{old[field]:,.0f} to {new[field]:,.0f} from {old['year_end']} to "
              f"{new['year_end']}", f"{pct(x)}/yr", _src(new))


def roe(years: list) -> dict:
    if len(years) < 2 or None in (years[-1]["net_profit"], years[-1]["equity"], years[-2]["equity"]):
        return _unknown("roe", "profit or equity missing for the latest 2 years")
    avg = (years[-1]["equity"] + years[-2]["equity"]) / 2
    if avg <= 0:
        return _unknown("roe", "equity is zero or negative")
    x = years[-1]["net_profit"] / avg
    s = SUPPORTS if x >= 0.15 else AGAINST if x < 0.08 else NEUTRAL
    return _f("roe", round(x, 5), s, f"profit {years[-1]['net_profit']:,.0f} on average equity {avg:,.0f}",
              pct(x), _src(years[-1]))


def debt(years: list) -> dict:
    if not years:
        return _unknown("debt", NO_FILE)
    y = years[-1]
    if y["financial"]:
        return _unknown("debt", "not used for banks and finance companies (borrowing is their business)")
    if y["total_debt"] is None or y["equity"] is None or y["equity"] <= 0:
        return _unknown("debt", "debt or equity missing, or equity not positive")
    x = y["total_debt"] / y["equity"]
    s = SUPPORTS if x <= 0.5 else AGAINST if x >= 1.5 else NEUTRAL
    return _f("debt", round(x, 4), s, f"debt {y['total_debt']:,.0f} against equity {y['equity']:,.0f}", f"{x:.2f}",
              _src(y))


def margin(years: list) -> dict:
    if len(years) < 4:
        return _unknown("margin", "fewer than 4 yearly results saved")
    def m(y):
        return None if not y["sales"] or y["operating_profit"] is None else y["operating_profit"] / y["sales"]
    new, old = m(years[-1]), m(years[-4])
    if new is None or old is None:
        return _unknown("margin", "sales or operating profit missing")
    x = new - old
    s = SUPPORTS if x >= 0.01 else AGAINST if x <= -0.03 else NEUTRAL
    return _f("margin", round(x, 5), s, f"{old * 100:.1f}% in {years[-4]['year_end'].year} to {new * 100:.1f}% in "
              f"{years[-1]['year_end'].year}", f"{x * 100:+.1f} pts", _src(years[-1]))


def cash(years: list) -> dict:
    last = years[-3:]
    if len(last) < 3 or any(y["cash_from_operations"] is None or y["net_profit"] is None for y in last):
        return _unknown("cash", "3 years of cash from operations and profit are not saved")
    profit = sum(y["net_profit"] for y in last)
    if profit <= 0:
        return _unknown("cash", "no profit over the last 3 years to compare with")
    x = sum(y["cash_from_operations"] for y in last) / profit
    s = SUPPORTS if x >= 0.8 else AGAINST if x < 0.5 else NEUTRAL
    return _f("cash", round(x, 4), s, f"{x:.2f} of each rupee of profit came in as cash over 3 years", f"{x:.2f}",
              _src(last[-1]))


def interest_cover(years: list) -> dict:
    if not years:
        return _unknown("interestCover", NO_FILE)
    y = years[-1]
    if y["financial"]:
        return _unknown("interestCover", "not used for banks and finance companies")
    if y["operating_profit"] is None or y["interest"] is None:
        return _unknown("interestCover", "operating profit or interest missing")
    if y["interest"] <= 0:
        return _f("interestCover", None, SUPPORTS, "no interest paid", "no interest", _src(y))
    x = y["operating_profit"] / y["interest"]
    s = SUPPORTS if x >= 5 else AGAINST if x < 2 else NEUTRAL
    return _f("interestCover", round(x, 3), s, f"operating profit is {x:.1f} times interest", f"{x:.1f}x", _src(y))


def promoter(holding: list) -> dict:
    if len(holding) < 5 or holding[-1]["promoter_pct"] is None or holding[-5]["promoter_pct"] is None:
        return _unknown("promoter", "5 quarters of shareholding are not saved")
    new, old = holding[-1], holding[-5]
    x = new["promoter_pct"] - old["promoter_pct"]
    s = SUPPORTS if x >= 0 else AGAINST if x <= -2 else NEUTRAL
    return _f("promoter", round(x, 3), s, f"{old['promoter_pct']:.2f}% at {old['quarter_end']} to "
              f"{new['promoter_pct']:.2f}% at {new['quarter_end']}", f"{x:+.2f} pts",
              f"{new['source'] or 'saved shareholding'}, filed {new['filed_on']}")


def pledge(holding: list) -> dict:
    if not holding or holding[-1]["pledged_pct"] is None:
        return _unknown("pledge", "pledged share not saved")
    new = holding[-1]
    x = new["pledged_pct"]
    s = SUPPORTS if x == 0 else AGAINST if x >= 10 else NEUTRAL
    return _f("pledge", x, s, f"{x:.2f}% of promoter shares pledged at {new['quarter_end']}", f"{x:.2f}%",
              f"{new['source'] or 'saved shareholding'}, filed {new['filed_on']}")


def valuation(years: list, price_on, price_now, split_between) -> dict:
    """price_on(day) -> real close on or before day; split_between(a, b) -> True if a split or bonus fell between."""
    if len(years) < 6:
        return _unknown("valuation", "fewer than 6 yearly results saved")
    now_eps = years[-1]["eps"]
    if not now_eps or now_eps <= 0 or price_now is None:
        return _unknown("valuation", "no positive earnings per share in the latest year")
    past = []
    for y in years[-6:-1]:
        p = price_on(y["year_end"])
        if y["eps"] and y["eps"] > 0 and p and not split_between(y["year_end"], years[-1]["year_end"]):
            past.append(p / y["eps"])
    if len(past) < 3:
        return _unknown("valuation", "fewer than 3 past year-end P/Es can be worked out")
    now, mid = price_now / now_eps, median(past)
    x = now / mid
    s = SUPPORTS if x <= 1.0 else AGAINST if x >= 1.5 else NEUTRAL
    return _f("valuation", round(x, 4), s, f"P/E {now:.1f} now against a median of {mid:.1f} at its last "
              f"{len(past)} year-ends", f"{x:.2f}x", _src(years[-1]))


def all_factors(folder: Path, symbol: str, as_of: date, price_on=None, price_now=None, split_between=None) -> list:
    years = read_years(folder / f"{symbol}_years.csv", as_of)
    holding = read_holding(folder / f"{symbol}_holding.csv", as_of)
    if not years and not holding:
        return [_unknown(k, NO_FILE) for k in NAMES]
    price_on = price_on or (lambda d: None)
    split_between = split_between or (lambda a, b: False)
    return [growth(years, "sales3", "sales"), growth(years, "profit3", "net_profit"), roe(years), debt(years),
            margin(years), cash(years), interest_cover(years), promoter(holding), pledge(holding),
            valuation(years, price_on, price_now, split_between)]
