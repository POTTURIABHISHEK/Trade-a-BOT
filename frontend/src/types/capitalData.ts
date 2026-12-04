/*
capitalData.ts

WHAT IT DOES : The shapes of the owner's money plan as Python sends and receives it.
WHY NEEDED   : One place says what a bucket, a plan, a warning and a check answer look like.
CHANGE IT    : when src/abhi_trader/risk/capital_plan.py changes what it sends.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (4 Dec 2026). Python judges every plan; these shapes only carry its answers.
*/

/** An amount the owner typed: rupees, or a percent (of the total for a bucket, of the bucket for its limits). */
export interface Money {
  mode: "rupees" | "percent";
  value: string | number;
}

export interface Bucket {
  id: string;
  name: string;
  on: boolean;
  mode: "PAPER" | "REAL";
  amount: Money;
  max_trade: Money | null;
  day_loss: Money | null;
  month_loss: Money | null;
  pause_fall_percent: string | number | null;
  profit: string; // "stay", "reserve" or "bucket:<id>"
  note: string;
}

export interface Plan {
  total: string | number;
  reserve: Money;
  borrowed: boolean;
  buckets: Bucket[];
  acknowledged: Record<string, string>; // warning code -> the owner's reason for keeping it
}

export interface CapitalWarning {
  code: string;
  text: string;
}

/** Rupees worked out by Python, as text with two decimals. */
export interface Figures {
  total: string;
  reserve: string;
  allocated: string;
  unallocated: string;
  buckets: Record<string, { amount: string; max_trade: string | null; day_loss: string | null; month_loss: string | null }>;
}

export interface CapitalLogRow {
  at: string;
  action: string;
  plan: string;
  reason: string;
  what_changed: string;
}

export interface CapitalCheck {
  blocks: string[];
  warnings: CapitalWarning[];
  figures: Figures | null;
}

export interface CapitalState extends CapitalCheck {
  saved: boolean;
  active: string | null;
  names: string[];
  plan: Plan;
  used: Record<string, string>;
  log: CapitalLogRow[];
  segments: { id: string; name: string; testedMinimum: number; rulePassed: boolean }[];
}

/** What a save, switch, delete or move comes back with. `done` is true only when Python confirmed it. */
export interface CapitalReply {
  done: boolean;
  message: string;
  problems: string[];
  state: CapitalState | null;
}
