/*
screenData.ts

WHAT IT DOES : Describes the shape of everything the screens show.
WHY NEEDED   : The screens and the Python side must agree on the data, and TypeScript then catches mistakes.
CHANGE IT    : when the Python side sends something new or renames something.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only). The Python side does not send this data yet.

Money and prices are TEXT, worked out by Python. The screens never calculate money or limits.
*/

export type Direction = "buy" | "short";
export type Confidence = "high" | "medium" | "low" | "unproven";

/** Mirrors Suggestion in orchestrator/make_suggestions.py */
export interface Suggestion {
  symbol: string;
  direction: Direction;
  quantity: number;
  entryLimit: string;
  stop: string;
  target: string | null;
  exitRule: string;
  confidence: Confidence;
  similarTrades: number;
  lossAtStop: string;
  rule: string;
  ruleVersion: string;
  conditionsPassed: string[];
  madeAt: string;
  expiresAt: string;
}

/** Mirrors Decision in orchestrator/make_suggestions.py */
export interface Decision {
  suggestions: Suggestion[];
  noTradeReasons: string[];
  rejected: { symbol: string; reasons: string[] }[];
}

/** An open trade together with Advice from position_guard/watch_open_trades.py */
export interface OpenTrade {
  symbol: string;
  direction: Direction;
  quantity: number;
  entryPrice: string;
  stop: string;
  target: string | null;
  lastPrice: string | null;
  lastPriceAt: string | null;
  action: "exit" | "hold" | "unknown";
  reason: string;
  warnings: string[];
}

export interface LimitLine {
  name: string;
  limit: string;
  now: string;
  blocking: boolean;
}

export interface Safety {
  stopOn: boolean | null; // null: the switch cannot be read
  stopReason: string | null;
  limits: LimitLine[];
}

export interface PastDecision {
  at: string;
  result: "suggested" | "no_trade";
  summary: string;
}

/** First-period result of one rules version of the opening range breakout test, from Python's record. */
export interface TestResult {
  version: string;
  state: "not_run" | "failed" | "passed";
  trades: number | null;
  profit: number | null; // rupees, after costs
  finishedAt: string | null;
  current: boolean; // the version in config/orb_test.toml now
}

/** Mirrors Controls.status() in dashboard/controls.py. Everything here is REAL, for this PC. */
export interface SystemStatus {
  stopOn: boolean;
  stopReason: string | null;
  download: {
    saved: number;
    needed: number;
    complete: boolean;
    stocksNotFound: number;
    lastSavedAt: string;
  } | null; // null: cannot be read
  strategyTest: "not_run" | "failed" | "passed" | null; // the current rules version
  strategyTests?: TestResult[] | null; // every version tried; null: cannot be read; missing: an old tool
  /** The 24-hour news watcher's last note (data/news_live/watch_state.json). null: it has not run here. Missing: an old tool. */
  newsWatch?: {
    last_attempt: string;
    last_success: string | null; // null: no feed has ever been read
    new_last: number;
    new_today: number;
    feeds_total: number;
    feeds_failed: number;
    problems: Record<string, string>;
    interval_minutes: number;
  } | null;
  checkedAt: string;
}

export interface Snapshot {
  source: "sample" | "live";
  asOf: string;
  decision: Decision;
  openTrades: OpenTrade[]; // urgent ones first, in the order Python sends them
  safety: Safety;
  history: PastDecision[];
}
