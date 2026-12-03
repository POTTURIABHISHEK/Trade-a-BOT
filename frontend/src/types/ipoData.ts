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
  scoredBy: string; // "Owner (with Claude)", "Gemini draft (model)", "Code rules (...)" or "Not scored yet"
  pageStrengths: string[];
  pageRisks: string[];
  cardSubscription: string;
  inLiveList: boolean;
  subscription: string;
  liveSources: string[];
  ownPageSaved?: boolean; // false: only the list page is saved, so most points cannot be scored
  foundOnSebi?: boolean; // found by the tool in SEBI's list of new filings (not in any saved page)
  priceBandFrom?: string; // the news headline the price band was taken from, when no page gave it
  news?: IpoNews;
  documentProblem?: string; // the SME offer document was found but its figures could not be read safely: why
  aiExplanation?: string; // Gemini's plain-words reading of the verdict; the score decides, never this
  aiLive?: IpoAiLive;
  aiReview?: IpoAiReview | null;
}

/** Gemini with Google Search: latest subscription and anchors (ipo_analysis/ipo_ai_review.py). */
export interface IpoAiLive {
  checkedAt?: string;
  problem?: string;
  subscription?: { overall: number; qib: number | null; nii: number | null; retail: number | null; asOf: string; source: string };
  anchors?: { text: string; source: string; quality?: number };
}

/** Gemini's reading of the official document: how many scores passed the quote check, and what was thrown away. */
export interface IpoAiReview {
  document: string;
  reviewedAt: string;
  kept: number;
  dropped: string[];
  model: string;
}

/** The panel's past verdicts against listing-day prices from NSE's daily files (ipo_analysis/ipo_track_record.py). */
export interface IpoTrackEntry {
  folder: string;
  company: string;
  board: string;
  priceBand: string;
  issuePrice: number | null;
  listingDate: string;
  rating: IpoRating | null;
  decision: "APPLY" | "AVOID";
  state: string;
  total: number;
  assessed: number;
  listing?: { symbol: string; day: string; open: number; close: number; openGainPercent: number; closeGainPercent: number; source: string };
  problem?: string;
}

export interface IpoTrackRecord {
  ipos: IpoTrackEntry[];
  summary: Partial<Record<"APPLY" | "AVOID", { count: number; averageCloseGainPercent: number | null; listedAboveIssue: number }>>;
}

/** Headlines about one IPO from the Google News RSS search (ipo_analysis/ipo_news.py). Reading only: never scored. */
export interface IpoNews {
  readAt: string;
  items: { title: string; link: string; source: string; tone: number; published: string }[];
  says: { price_band?: string; band_from?: string; subscription_news?: string };
}

export interface IpoList {
  builtAt: string;
  ipos: IpoScore[];
  problems: string[];
  liveFetchedAt: string;
  refresh: { state: "running" | "done" | "failed"; message: string; at: string } | null;
  trackRecord?: IpoTrackRecord;
}
