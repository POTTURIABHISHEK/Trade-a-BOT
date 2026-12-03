/*
marketSections.ts

WHAT IT DOES : Says, for each of the five market sections, what is built, what is not, and what comes next.
WHY NEEDED   : The screens must show the true state of each section, never a made-up figure.
CHANGE IT    : when a section gains or loses something, or its state changes. Update AS_OF too.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (screen text only). Written by hand from docs/MARKET_SECTIONS_PLAN.md (approved
               30 Nov 2026). It is not live and holds no market figures.
*/
export const AS_OF = "3 Dec 2026";

export interface MarketSection {
  title: string;
  covers: string;
  state: "Not built" | "Research only" | "Information only" | "Paper trading";
  today: readonly string[];
  willShow: readonly string[];
  stillNeeded: readonly string[];
}

export const MARKET_SECTIONS = {
  intraday: {
    title: "Intraday",
    covers: "Shares bought and sold the same day",
    state: "Research only",
    today: [
      "Strategy tests on saved prices. No strategy is approved.",
      "Rule matching and money limits, tried with a pretend broker only.",
    ],
    willShow: ["Today's market condition", "Shares with unusual volume or movement", "Why there is no trade"],
    stillNeeded: ["Live prices", "A rule that passes its test and paper period, then your approval"],
  },
  fno: {
    title: "F&O",
    covers: "Futures and options",
    state: "Paper trading",
    today: [
      "23 NIFTY option situation cards are approved for PAPER trading (the round-W1 system, from 2 Dec 2026).",
      "Run by Live Paper Day with live Kotak bid / ask; the paper record is in data/live_day_check. No real orders.",
      "None is approved for real money: that needs the paper month to pass, then your approval.",
    ],
    willShow: ["Index option prices and expiry dates", "A position's cost and largest possible loss"],
    stillNeeded: [
      "1-minute option prices (only for exits during the day; the system holds to expiry)",
      "The paper month to pass, then your approval for real money",
    ],
  },
  shortterm: {
    title: "Short term",
    covers: "Held for days to weeks",
    state: "Research only",
    today: [
      "NSE daily price files are saved and checked.",
      "A test of six swing rules is built and tried on made-up prices only. It has not been run on real prices.",
    ],
    willShow: ["Shares with a strong or weak trend", "Volume changes", "Recent price range"],
    stillNeeded: [
      "NSE record of splits, bonuses, rights issues and demergers, 2016 to 2024",
      "Your Kotak delivery charges",
      "A rule that passes its tests, then your approval",
      "Company results dates",
      "Money rules for holding overnight",
    ],
  },
  longterm: {
    title: "Long term",
    covers: "Held for months to years. Shares first; index funds and ETFs later.",
    state: "Paper trading",
    today: [
      "Every share in the saved NSE files, 2016 to the latest saved day: returns over 1, 3, 5 and 10 years beside NIFTY.",
      "Year by year, with dividends from NSE's record (2016-2024), largest fall, price swing and traded value.",
      "Figures that cross a price break we cannot explain are shown as not known.",
      "Deciding factors on each share page (technical, results, management calls, news), each with its reason. No verdict: the draft rule did not pass its 2017-2024 test.",
      "Paper trading, automatic: the chosen momentum strategy (top 10, hold 6 months) on Rs 1 lakh of paper money from the 30 Nov 2026 close, beside NIFTY. The dashboard downloads NSE's daily files and books the paper buys and sells every weekday evening, and shows the plan for the next month-end. Paper only, no real orders.",
    ],
    willShow: ["Company results, debt and profit", "Who owns the company", "Index funds and ETFs"],
    stillNeeded: [
      "Company results, profit and debt: no permitted source is saved yet",
      "Who owns the company (shareholding): no permitted source is saved yet",
      "Conference-call and meeting transcripts: none saved yet (filed by companies with the exchange)",
      "Splits, bonuses and dividends after 2024: NSE's 2025-2026 company-action record is not saved yet",
      "Real orders: the paper period, your money limits, and Kotak order code checked by you (docs/TRADING_AUTOMATION_PLAN.md section 4)",
    ],
  },
  ipo: {
    title: "New IPOs",
    covers: "Main-board and SME issues, the one closing soonest first",
    state: "Research only",
    today: [
      "A separate tool on this PC (IPO Analysis) reads a prospectus. You confirm the figures. It ends in APPLY or AVOID.",
      "A 100-point scorecard (100 points in 10 groups, plus red flags) gives each IPO a rating: Excellent, Very Good, Good, Average or Worst. Good and above is APPLY; Average and Worst is AVOID.",
      "Code rules score what the saved ipoindex pages show; your own scorecard always wins. The grade limits have not been tested on past IPOs.",
    ],
    willShow: [
      "Open and coming issues: dates, price band, lot and money needed",
      "Subscription figures",
      "Facts and risks from the prospectus, with their source",
      "After listing: price compared with the issue price",
    ],
    stillNeeded: [
      "IPO data from a source we are allowed to use",
      "A first run on a real prospectus",
      "A test on past IPOs, including those that fell, before APPLY or AVOID can be relied on",
    ],
  },
} as const satisfies Record<string, MarketSection>;

export type SectionName = keyof typeof MARKET_SECTIONS;
