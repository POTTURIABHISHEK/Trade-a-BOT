/*
longTerm.test.tsx

WHAT IT DOES : Checks that the Long term screen shows only measured facts: unknown figures say "not known", warnings
               are shown, nothing says buy or sell, and a missing or silent Python side is never shown as data.
WHY NEEDED   : A blank shown as 0%, or a hidden price break, would mislead a long-term decision.
CHANGE IT    : when the Long term screen's behaviour changes.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT. Uses made-up shares only.
RUN          : npm test   (in the frontend folder)

@vitest-environment jsdom
*/
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import { Company, day, FactorCard, LongTermPage, PaperPanel, percent, rupees } from "../pages/LongTermPage";
import type { DashboardApi } from "../services/dashboardApi";
import type { FactorReadout, LongTermCompany, LongTermList, LongTermPaper, LongTermRow } from "../types/longTermData";

afterEach(cleanup);
const text = () => document.body.textContent ?? "";
const ADVICE = /\b(buy|sell|hold|recommend|target price|strong pick)\b/i;
const ADVICE_ALLOWED = "Nothing here says buy, sell or hold.";

const row = (symbol: string, extra: Partial<LongTermRow> = {}): LongTermRow => ({
  symbol,
  name: `${symbol} Made Up Limited`,
  lastDay: "2026-11-27",
  lastClose: 100,
  stillTrading: true,
  firstDay: "2016-01-01",
  change1: 0.1,
  perYear3: 0.05,
  perYear5: null,
  perYear10: null,
  largestFall: -0.3,
  priceSwing: 0.25,
  medianValue: 5e7,
  daysOutsideEq: 0,
  untrustedBreaks: 0,
  ...extra,
});

const LIST: LongTermList = {
  version: "test",
  builtAt: "2026-12-01T12:00:00+05:30",
  firstDay: "2016-01-01",
  lastDay: "2026-11-27",
  marketDays: 2702,
  actionsCover: "2016-2024",
  niftyFrom: "2016-11-28",
  niftyTo: "2026-11-27",
  counts: {},
  companies: [
    row("AAA", { change1: 0.5 }),
    row("BBB", { change1: -0.2 }),
    row("TINY", { medianValue: 1000 }),
    row("GONE", { stillTrading: false, lastDay: "2019-05-02" }),
  ],
};

const COMPANY: LongTermCompany = {
  symbol: "AAA",
  firstSymbol: "AAA",
  name: "AAA Made Up Limited",
  isin: "INE000A01010",
  listed: "2001-01-01",
  faceValue: "10",
  otherSymbols: [],
  firstDay: "2016-01-01",
  lastDay: "2026-11-27",
  stillTrading: true,
  lastClose: 1234.5,
  lastSeries: "EQ",
  trustedFrom: "2025-06-02",
  windows: [
    { years: 1, from: "2025-11-27", to: "2026-11-27", change: 0.12, perYear: null, niftyChange: 0.05, niftyPerYear: null, notKnownBecause: null },
    { years: 3, from: "2023-11-27", to: "2026-11-27", change: null, perYear: null, niftyChange: 0.4, niftyPerYear: 0.12, notKnownBecause: "an untrusted price break falls inside" },
    { years: 5, from: null, to: "2026-11-27", change: null, perYear: null, niftyChange: null, niftyPerYear: null, notKnownBecause: "not enough saved history" },
    { years: 10, from: null, to: "2026-11-27", change: null, perYear: null, niftyChange: null, niftyPerYear: null, notKnownBecause: "not enough saved history" },
  ],
  years: [
    { year: 2024, from: "2023-12-29", to: "2024-12-31", partYear: false, change: 0.2, niftyChange: 0.09, dividendRupees: 5, dividendYield: 0.01 },
    { year: 2025, from: "2024-12-31", to: "2025-12-31", partYear: false, change: null, niftyChange: 0.1, dividendRupees: 0, dividendYield: 0 },
  ],
  largestFall: { fall: -0.25, highDay: "2025-07-01", lowDay: "2025-09-01", backToHighDay: null, since: "2025-06-02" },
  priceSwing: 0.3,
  yearRange: { high: 1400, low: 900, since: "2025-11-28" },
  trading: { medianValue: 2.5e8, daysTraded: 250, marketDays: 250, daysOutsideEq: 3 },
  dividends: [{ day: "2024-07-01", rupees: 5, text: "Dividend - Rs 5 Per Share", yield: 0.01 }],
  splitsAndBonuses: [],
  breaks: [{ day: "2025-06-02", ratio: 0.5, kind: "looks like a split or bonus with no record", untrusted: true }],
  chart: [
    ["2025-06-02", 100, 100],
    ["2025-06-30", 104, 101],
    ["2025-07-31", 110, null],
    ["2026-11-27", 120, 108],
  ],
};

function api(changes: Partial<DashboardApi> = {}): DashboardApi {
  return {
    isLoggedIn: async () => true,
    isOutdated: async () => false,
    logIn: async () => ({ done: true, message: "" }),
    logOut: async () => true,
    status: async () => null,
    stop: async () => ({ done: false, message: "" }),
    resume: async () => ({ done: false, message: "" }),
    longTermList: async () => ({ kind: "ok", data: LIST }),
    longTermPaper: async () => ({ kind: "missing", message: "Long-term paper trading has not run yet." }),
    longTermCompany: async () => ({ kind: "ok", data: COMPANY }),
    ipoList: async () => ({ kind: "missing", message: "No IPO ratings yet." }),
    ipoRefresh: async () => ({ done: false, message: "Not set up." }),
    paperRunState: async () => ({ kind: "ok", data: { state: "never", message: "No automatic run yet.", at: "" } }),
    paperRun: async () => ({ done: false, message: "Not set up." }),
    capital: async () => ({ kind: "missing", message: "No money plan here." }),
    capitalCheck: async () => ({ kind: "missing", message: "Not checked." }),
    capitalChange: async () => ({ done: false, message: "Not set up.", problems: [], state: null }),
    ...changes,
  };
}

test("unknown is written as not known, never as zero", () => {
  expect(percent(null)).toBe("not known");
  expect(percent(undefined)).toBe("not known");
  expect(percent(Number.NaN)).toBe("not known");
  expect(percent(0.1234)).toBe("+12.3%");
  expect(percent(-0.05)).toBe("-5.0%");
  expect(rupees(null)).toBe("not known");
  expect(rupees(2.5e8)).toBe("Rs 25.0 crore");
  expect(rupees(3.2e5)).toBe("Rs 3.2 lakh");
  expect(day(null)).toBe("not known");
  expect(day("2026-11-27")).toBe("27 Nov 2026");
});

test("the list hides thinly traded and stopped shares by default, and finds them when asked", async () => {
  render(<LongTermPage api={api()} onLoggedOut={() => {}} />);
  await screen.findByText("AAA");
  expect(text()).toContain("BBB");
  expect(text()).not.toContain("TINY");
  expect(text()).not.toContain("GONE");
  fireEvent.change(screen.getByRole("searchbox"), { target: { value: "gone" } });
  expect(text()).not.toContain("GONE"); // still hidden: not trading on the latest day
  fireEvent.click(screen.getByRole("checkbox"));
  expect(text()).toContain("GONE");
  expect(text()).toContain("Last traded 2 May 2019");
});

test("the page says paper trading and gives no advice", async () => {
  render(<LongTermPage api={api()} onLoggedOut={() => {}} />);
  await screen.findByText("AAA");
  expect(text()).toContain("Paper trading");
  expect(text()).toContain("No suggestions");
  expect(text().replace(ADVICE_ALLOWED, "")).not.toMatch(ADVICE);
});

test("a share page shows unknown figures, the reason, and its warnings", async () => {
  render(<Company c={COMPANY} />);
  expect(text()).toContain("not known, an untrusted price break falls inside");
  expect(text()).toContain("not enough saved history");
  expect(text()).toContain("Read before using these figures");
  expect(text()).toContain("NSE's 2025-2026 company-action record is not saved yet");
  expect(text()).toContain("Traded outside the normal EQ series on 3");
  expect(text()).toContain("not back to that high yet");
  expect(text()).not.toMatch(ADVICE);
  expect(screen.getByRole("img").getAttribute("aria-label")).toContain("NIFTY 50 to 108");
});

test("dividends after 2024 are not known, not none", () => {
  render(<Company c={COMPANY} />);
  const year2025 = screen.getByText("2025").closest("tr");
  expect(year2025?.textContent).toContain("not known");
  expect(year2025?.textContent).not.toContain("none");
});

test("facts not built, or a silent tool, are said plainly and show no table", async () => {
  render(
    <LongTermPage
      api={api({ longTermList: async () => ({ kind: "missing", message: "Long-term facts are not built yet." }) })}
      onLoggedOut={() => {}}
    />,
  );
  await screen.findByText("Long-term facts are not built yet.");
  expect(screen.queryByRole("table")).toBeNull();
  cleanup();
  render(<LongTermPage api={api({ longTermList: async () => ({ kind: "no_answer" }) })} onLoggedOut={() => {}} />);
  await screen.findByRole("alert");
  expect(text()).toContain("The tool did not answer");
  expect(screen.queryByRole("table")).toBeNull();
});

test("opening a share and going back", async () => {
  render(<LongTermPage api={api()} onLoggedOut={() => {}} />);
  fireEvent.click(await screen.findByRole("button", { name: "AAA" }));
  await screen.findByText("Growth of 100, beside NIFTY 50");
  fireEvent.click(screen.getByRole("button", { name: "Back to the list" }));
  await screen.findByRole("searchbox");
});

test("a logged-out answer sends you to the login", async () => {
  let out = false;
  render(<LongTermPage api={api({ longTermList: async () => ({ kind: "logged_out" }) })} onLoggedOut={() => (out = true)} />);
  await screen.findByText("Not known yet");
  await new Promise((r) => setTimeout(r, 0));
  expect(out).toBe(true);
});

const NOTE = "No buy or not-buy verdict is shown. The rule has not passed its test.";
const READOUT: FactorReadout = {
  asOf: "2026-11-27",
  verdict: null,
  verdictNote: NOTE,
  groups: [
    {
      key: "technical",
      name: "Technical (prices)",
      counts: { supports: 1, against: 1, neutral: 0, "not known": 0 },
      factors: [
        { key: "trend", group: "technical", name: "Long trend (200-day average)", value: 0.05, shown: "+5.0%", side: "supports", why: "close is +5.0% against its 200-day average", source: "NSE daily prices" },
        { key: "swing", group: "technical", name: "Price swing (a year)", value: 0.6, shown: "60%", side: "against", why: "daily moves come to 60% a year", source: "NSE daily prices" },
      ],
    },
    {
      key: "fundamental",
      name: "Fundamental (results and ownership)",
      counts: { supports: 0, against: 0, neutral: 0, "not known": 1 },
      factors: [
        { key: "roe", group: "fundamental", name: "Return on equity", value: null, shown: null, side: "not known", why: "no results file saved for this share", source: "" },
      ],
    },
    {
      key: "calls",
      name: "Management calls and meetings",
      counts: { supports: 0, against: 0, neutral: 1, "not known": 0 },
      factors: [
        { key: "callTone", group: "calls", name: "Tone of the latest call", value: 0.1, shown: "+0.10", side: "neutral", why: "4 positive and 3 caution phrases", source: "transcript 2026-11-10.txt", quotes: { positive: [{ text: "We see strong demand.", phrases: ["strong demand"] }], caution: [] } },
      ],
    },
  ],
};

test("the deciding factors show each side and reason, quote what was said, and give no verdict", () => {
  render(<FactorCard readout={READOUT} />);
  expect(text()).toContain("Deciding factors, as of 27 Nov 2026");
  expect(text()).toContain("1 support, 1 against, 0 neutral, 0 not known");
  expect(text()).toContain("not known yet");
  expect(text()).toContain("no results file saved for this share");
  expect(text()).toContain('"We see strong demand." [strong demand]');
  expect(text()).toContain("No verdict");
  expect(text().replace(NOTE, "")).not.toMatch(ADVICE);
});

test("a share page built before the factors existed says so", () => {
  render(<Company c={COMPANY} />);
  expect(text()).toContain("Not built yet for this share");
  cleanup();
  render(<Company c={{ ...COMPANY, factors: READOUT }} />);
  expect(text()).toContain("Long trend (200-day average)");
});

const PAPER: LongTermPaper = {
  paperOnly: true,
  madeAt: "2026-12-02T20:00",
  rule: "ramom top 10, skip swing > 60%, hold 6 months",
  capital: 100000,
  start: "2026-11-30",
  newestPrices: "2026-12-02",
  status: "running",
  message: "Judge it after 3 years (plan section 13); one month or one trade says little.",
  firstBuyDay: "2026-11-30",
  value: 101234,
  change: 0.01234,
  niftyChange: -0.004,
  closed: 0,
  won: 0,
  open: [
    { slot: 1, share: "AAA", boughtOn: "2026-11-30", buyPrice: 100, lastPrice: 103, lastDay: "2026-12-02", change: 0.03, sellFrom: "May 2027" },
  ],
  empty: [{ slot: 2, money: 9970 }],
  history: [{ day: "2026-11-30", action: "BUY", share: "AAA", price: 100, money: 9970, change: null, why: "month-end momentum pick" }],
};

test("the paper panel shows paper money, NIFTY beside it, open paper positions, and says paper only", async () => {
  render(<PaperPanel api={api({ longTermPaper: async () => ({ kind: "ok", data: PAPER }) })} onLoggedOut={() => {}} />);
  await screen.findByText("Open paper positions (1)");
  expect(text()).toContain("Paper only");
  expect(text()).toContain("No real orders");
  expect(text()).toContain("Not a suggestion");
  expect(text()).toContain("Rs 1.0 lakh");
  expect(text()).toContain("+1.2%");
  expect(text()).toContain("-0.4%");
  expect(text()).toContain("none closed yet");
  expect(text()).toContain("month-end of May 2027");
  expect(text()).toContain("Empty, Rs 9,970");
  expect(text()).toContain("Paper buy");
  expect(text()).not.toMatch(/(recommend|target price|strong pick)/i);
});

test("the paper panel says when it is waiting or not run yet, never showing figures", async () => {
  const waiting = { ...PAPER, status: "waiting" as const, value: null, change: null, open: [], empty: [], history: [],
    message: "Waiting for the first paper buys at the 30 Nov 2026 month-end close." };
  render(<PaperPanel api={api({ longTermPaper: async () => ({ kind: "ok", data: waiting }) })} onLoggedOut={() => {}} />);
  await screen.findByText(/Waiting for the first paper buys/);
  expect(text()).not.toContain("Paper money now");
  cleanup();
  render(<PaperPanel api={api()} onLoggedOut={() => {}} />);
  await screen.findByText("Long-term paper trading has not run yet.");
});

test("the paper panel shows the plan for the next month-end with whole shares", async () => {
  const planned = {
    ...PAPER,
    open: [{ ...PAPER.open[0]!, shares: 99 }],
    plan: {
      decisionMonthEnd: "2026-12-31",
      pricesFrom: "2026-12-02",
      dueToSell: [],
      slotsToFill: 1,
      wouldBuy: [{ share: "BBB", price: 250, money: 9940, shares: 39 }],
      stopped: "",
      note: "Paper only: not a suggestion to buy or sell.",
    },
  };
  render(<PaperPanel api={api({ longTermPaper: async () => ({ kind: "ok", data: planned }) })} onLoggedOut={() => {}} />);
  await screen.findByText(/Plan for the next month-end: last trading day of December 2026/);
  expect(text()).toContain("BBB");
  expect(text()).toContain("39");
  expect(text()).toContain("99");
  expect(text()).toContain("Due to be sold: none");
});

test("the run button starts a paper run and shows the answer", async () => {
  let started = 0;
  render(
    <PaperPanel
      api={api({
        paperRun: async () => {
          started += 1;
          return { done: true, message: "Paper trading started." };
        },
      })}
      onLoggedOut={() => {}}
    />,
  );
  fireEvent.click(await screen.findByRole("button", { name: "Run paper trading now" }));
  await screen.findByText("Paper trading started.");
  expect(started).toBe(1);
});

test("a running paper run disables the button", async () => {
  render(
    <PaperPanel
      api={api({
        paperRunState: async () => ({ kind: "ok", data: { state: "running", message: "Downloading...", at: "2026-12-03T19:16:00+05:30" } }),
      })}
      onLoggedOut={() => {}}
    />,
  );
  const button = await screen.findByRole("button", { name: "Running..." });
  expect((button as HTMLButtonElement).disabled).toBe(true);
  expect(text()).toContain("Downloading...");
});
