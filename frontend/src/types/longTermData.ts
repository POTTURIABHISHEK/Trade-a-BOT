/*
longTermData.ts

WHAT IT DOES : The shape of the long-term facts, matching what long_term/build_long_term_facts.py writes, and of
               the paper trading summary written by long_term/paper_long_term.py (paper.json).
WHY NEEDED   : The Long term screen reads these files; a wrong field name would show blanks as if they were facts.
CHANGE IT    : when build_long_term_facts.py writes a field differently. Keep both in step.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT. null always means "not known", never zero.
*/

/** One share in the list. Changes are fractions: 0.12 means +12%. */
export interface LongTermRow {
  symbol: string;
  name: string | null;
  lastDay: string;
  lastClose: number;
  stillTrading: boolean;
  firstDay: string;
  change1: number | null;
  perYear3: number | null;
  perYear5: number | null;
  perYear10: number | null;
  largestFall: number | null;
  priceSwing: number | null;
  medianValue: number | null;
  daysOutsideEq: number;
  untrustedBreaks: number;
}

export interface LongTermList {
  version: string;
  builtAt: string;
  firstDay: string;
  lastDay: string;
  marketDays: number;
  actionsCover: string | null;
  niftyFrom: string | null;
  niftyTo: string | null;
  counts: Record<string, number>;
  companies: LongTermRow[];
}

export interface ReturnWindow {
  years: number;
  from: string | null;
  to: string;
  change: number | null;
  perYear: number | null;
  niftyChange: number | null;
  niftyPerYear: number | null;
  notKnownBecause: string | null;
}

export interface YearRow {
  year: number;
  from: string;
  to: string;
  partYear: boolean;
  change: number | null;
  niftyChange: number | null;
  dividendRupees: number;
  dividendYield: number | null;
}

export interface PriceBreak {
  day: string;
  ratio: number;
  kind: string;
  untrusted: boolean;
}

export interface LongTermCompany {
  symbol: string;
  firstSymbol: string;
  name: string | null;
  isin: string | null;
  listed: string | null;
  faceValue: string | null;
  otherSymbols: string[];
  firstDay: string;
  lastDay: string;
  stillTrading: boolean;
  lastClose: number;
  lastSeries: string;
  trustedFrom: string;
  windows: ReturnWindow[];
  years: YearRow[];
  largestFall: { fall: number | null; highDay: string; lowDay: string; backToHighDay: string | null; since: string };
  priceSwing: number | null;
  yearRange: { high: number | null; low: number | null; since: string | null };
  trading: { medianValue: number | null; daysTraded: number; marketDays: number; daysOutsideEq: number };
  dividends: { day: string; rupees: number; text: string; yield: number | null }[];
  splitsAndBonuses: { day: string; factor: number; text: string }[];
  breaks: PriceBreak[];
  /** [day, share (100 at start), NIFTY (100 at start) or null] */
  chart: [string, number, number | null][];
  /** Missing in facts built before the deciding factors were added. */
  factors?: FactorReadout;
}

export type FactorSide = "supports" | "against" | "neutral" | "not known";

export interface FactorQuote {
  text: string;
  phrases?: string[];
  day?: string;
  source?: string;
}

/** One deciding factor (docs/LONG_TERM_FACTORS_PLAN.md). value is null when not known. */
export interface Factor {
  key: string;
  group: string;
  name: string;
  value: number | string | null;
  shown: string | null;
  side: FactorSide;
  why: string;
  source: string;
  quotes?: { positive: FactorQuote[]; caution: FactorQuote[] };
}

export interface FactorGroup {
  key: string;
  name: string;
  counts: Record<FactorSide, number>;
  factors: Factor[];
}

/** verdict stays null until a combining rule passes its test and the owner approves it. */
export interface FactorReadout {
  asOf: string;
  groups: FactorGroup[];
  verdict: null;
  verdictNote: string;
}

/** What a request for long-term facts can come back with. */
export type LongTermAnswer<T> =
  | { kind: "ok"; data: T }
  | { kind: "logged_out" }
  | { kind: "missing"; message: string }
  | { kind: "no_answer" };

/** Long-term PAPER trading (paper.json). Changes are fractions; null means not known. No real orders. */
export interface PaperPosition {
  slot: number;
  share: string;
  boughtOn: string;
  buyPrice: number;
  lastPrice: number;
  lastDay: string;
  change: number;
  sellFrom: string;
  shares?: number; // whole shares the slot's money bought at the buy price
}

export interface PaperEvent {
  day: string;
  action: "BUY" | "SELL";
  share: string;
  price: number;
  money: number;
  change: number | null;
  why: string;
}

export interface LongTermPaper {
  paperOnly: true;
  madeAt: string;
  rule: string;
  capital: number;
  start: string;
  newestPrices: string;
  status: "waiting" | "running";
  message: string;
  firstBuyDay: string | null;
  value: number | null;
  change: number | null;
  niftyChange: number | null;
  closed: number;
  won: number;
  open: PaperPosition[];
  empty: { slot: number; money: number }[];
  history: PaperEvent[];
  plan?: PaperPlan;
}

/** What the paper system will do at the next month-end (long_term/paper_long_term.py plan()). Shown, never booked. */
export interface PaperPlan {
  decisionMonthEnd: string;
  pricesFrom: string;
  dueToSell: { share: string; boughtOn: string }[];
  slotsToFill: number;
  wouldBuy: { share: string; price: number; money: number; shares: number }[];
  stopped: string;
  note: string;
}

/** The automatic paper-trading run (long_term/paper_auto.py). */
export interface PaperRunState {
  state: "never" | "running" | "done" | "failed";
  message: string;
  at: string;
  started?: string;
}
