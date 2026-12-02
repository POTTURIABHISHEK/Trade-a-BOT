/*
sampleData.ts

WHAT IT DOES : Holds made-up examples for designing the screens: a normal day, a No trade day and an urgent day.
WHY NEEDED   : The screens can be seen and checked before the Python side is connected.
CHANGE IT    : when you want the screens to show another example situation.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only). EVERY VALUE IS MADE UP. The stock names are not real.

The limit amounts copy config/risk_limits.toml by hand. They are examples here, not the working limits.
*/
import type { LimitLine, OpenTrade, Snapshot, Suggestion } from "../types/screenData";

export const SCENARIOS = {
  normal: "A day with a suggestion",
  noTrade: "A No trade day",
  urgent: "Something urgent",
} as const;

export type Scenario = keyof typeof SCENARIOS;

const AS_OF = "2026-12-01T10:00:00+05:30";

const suggestion: Suggestion = {
  symbol: "SAMPLE-A",
  direction: "buy",
  quantity: 18,
  entryLimit: "501.00",
  stop: "494.00",
  target: "515.00",
  exitRule: "Stop, target, or close from 3:10 PM",
  confidence: "medium",
  similarTrades: 50,
  lossAtStop: "142.10",
  rule: "made_up_rule",
  ruleVersion: "1",
  conditionsPassed: ["Volume is at least 2 times usual", "Price crossed the entry level"],
  madeAt: AS_OF,
  expiresAt: "2026-12-01T10:02:00+05:30",
};

const holding: OpenTrade = {
  symbol: "SAMPLE-B",
  direction: "short",
  quantity: 20,
  entryPrice: "300.00",
  stop: "304.00",
  target: "292.00",
  lastPrice: "298.40",
  lastPriceAt: "2026-12-01T09:59:58+05:30",
  action: "hold",
  reason: "No exit rule is met",
  warnings: [],
};

// In the urgent example the daily loss, open positions and losing trades are all at their limits.
const limits = (used: { loss: string; open: string; trades: string; losing: string }, full = false): LimitLine[] => [
  { name: "Daily loss: stop new trades", limit: "Rs 900", now: used.loss, blocking: full },
  { name: "Open positions", limit: "2", now: used.open, blocking: full },
  { name: "New trades today", limit: "3", now: used.trades, blocking: false },
  { name: "Losing trades before a pause", limit: "2", now: used.losing, blocking: full },
  { name: "Risk for one trade", limit: "High Rs 300, Medium Rs 150", now: "-", blocking: false },
  { name: "Fall from highest value: pause", limit: "Rs 6,000", now: "Rs 0", blocking: false },
];

const history: Snapshot["history"] = [
  { at: "2026-12-01T09:45:00+05:30", result: "no_trade", summary: "No rule matched completely" },
  { at: AS_OF, result: "suggested", summary: "SAMPLE-A buy, made-up rule" },
];

// This is true today, so the sample does not invent a test result.
const tests: Snapshot["tests"] = [
  {
    strategy: "Opening range breakout",
    version: "orb-in-1",
    state: "not_run",
    note: "No result when these screens were made. This line is not updated automatically.",
  },
];

export function sampleSnapshot(scenario: Scenario): Snapshot {
  const base: Snapshot = {
    source: "sample",
    asOf: AS_OF,
    decision: {
      suggestions: [suggestion],
      noTradeReasons: [],
      rejected: [{ symbol: "SAMPLE-C", reasons: ["made_up_rule: the price has already moved too far: missed"] }],
    },
    openTrades: [holding],
    safety: {
      stopOn: false,
      stopReason: null,
      limits: limits({ loss: "Rs 0 lost", open: "1", trades: "1", losing: "0" }),
    },
    history,
    tests,
  };
  if (scenario === "noTrade") {
    return {
      ...base,
      decision: {
        suggestions: [],
        noTradeReasons: ["stress is unknown: missing: trading halt status", "there is no approved rule"],
        rejected: [],
      },
      openTrades: [],
      history: history.slice(0, 1),
    };
  }
  if (scenario === "urgent") {
    return {
      ...base,
      decision: { suggestions: [], noTradeReasons: ["Sample: the daily loss limit is reached"], rejected: [] },
      openTrades: [
        {
          ...holding,
          symbol: "SAMPLE-D",
          direction: "buy",
          entryPrice: "200.00",
          stop: "196.00",
          target: "208.00",
          lastPrice: "195.80",
          action: "exit",
          reason: "The stop is hit",
          warnings: ["Half of the planned loss is reached: check the time, market and sector"],
        },
        {
          ...holding,
          lastPrice: null,
          lastPriceAt: null,
          action: "unknown",
          reason: "There is no fresh price: the stop and target cannot be checked",
          warnings: ["No fresh price: check this trade and its stop at the broker yourself"],
        },
      ],
      safety: {
        stopOn: true,
        stopReason: "sample reason",
        limits: limits({ loss: "Rs 910 lost", open: "2", trades: "2", losing: "2" }, true),
      },
    };
  }
  return base;
}
