/*
ipoData.ts

WHAT IT DOES : The shape of data/ipo/ratings.json, matching what ipo_analysis/ipo_scorecard.py writes.
WHY NEEDED   : The New IPOs screen reads this file; a wrong field name would show blanks as if they were facts.
CHANGE IT    : when ipo_scorecard.py writes a field differently. Keep both in step.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (2 Dec 2026). A null score means "not assessed", never zero.
*/

export type IpoRating = "Excellent" | "Very Good" | "Good" | "Average" | "Worst";

export interface IpoMetric {
  key: string;
  group: string;
  label: string;
  most: number;
  score: number | null;
  note: string;
  source: string;
}

export interface IpoGroup {
  group: string;
  most: number;
  earned: number;
  assessed: number;
}

export interface IpoScore {
  folder: string;
  company: string;
  board: string;
  status: string;
  priceBand: string;
  lot: number | null;
  openDate: string;
  closeDate: string;
  listingDate: string;
  issueSizeCrore: number | null;
  objective: string;
  scoredOn: string;
  summary: string;
  sources: string[];
  total: number;
  assessed: number;
  bestTotal: number;
  state: "Final" | "Provisional" | "Quick" | "Not rated";
  rating: IpoRating | null;
  decision: "APPLY" | "AVOID";
  reason: string;
  worstCaseRating: IpoRating;
  bestCaseRating: IpoRating;
  longTermView: number | null;
  listingView: number | null;
  groups: IpoGroup[];
  metrics: IpoMetric[];
  redFlags: { key: string; level: "critical" | "major"; text: string }[];
  unknownRedFlags: string[];
  pros: string[];
  cons: string[];
  scoredBy: string; // "Owner (with Claude)", "ChatGPT draft (model)", "Code rules (...)" or "Not scored yet"
  pageStrengths: string[];
  pageRisks: string[];
  cardSubscription: string;
  inLiveList: boolean;
  subscription: string;
  liveSources: string[];
}

export interface IpoList {
  builtAt: string;
  ipos: IpoScore[];
  problems: string[];
  liveFetchedAt: string;
  refresh: { state: "running" | "done" | "failed"; message: string; at: string } | null;
}
