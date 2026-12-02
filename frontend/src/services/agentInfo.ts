/*
agentInfo.ts

WHAT IT DOES : Lists the agents of the design, what each one does and how much of it is built.
WHY NEEDED   : The 3D view must tell the truth: a planned part must not look like a working one.
CHANGE IT    : whenever docs/PROJECT_STATUS.md changes for one of these parts.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only). Written by hand on 29 Nov 2026; it does not update itself.
*/
export type BuildState = "built" | "partly" | "not_built";

export const STATE_WORDS: Record<BuildState, string> = {
  built: "Built, not used live",
  partly: "Partly built",
  not_built: "Not built",
};

export interface AgentInfo {
  id: string;
  name: string;
  job: string;
  state: BuildState;
  today: string;
}

export const MASTER: AgentInfo = {
  id: "orchestrator",
  name: "Master orchestrator",
  job: "Runs the steps in order and lets nothing skip a safety check.",
  state: "partly",
  today: "Safe start, Stop and the path to a suggestion are built. Running a whole day by itself is not.",
};

// in the order information moves through them
export const AGENTS: AgentInfo[] = [
  {
    id: "market_data",
    name: "Market data",
    job: "Brings prices and checks that they are complete and fresh.",
    state: "partly",
    today: "Reads and checks saved history. No live prices yet.",
  },
  {
    id: "news",
    name: "News intelligence",
    job: "Collects trusted news and asks the AI only when something triggers it.",
    state: "not_built",
    today: "Nothing collects news yet.",
  },
  {
    id: "technical",
    name: "Technical analyst",
    job: "Works out indicators by fixed formulas.",
    state: "built",
    today: "Built and tested on saved daily prices.",
  },
  {
    id: "regime",
    name: "Market regime",
    job: "Describes the day: direction, swings and stress. Unclear is never treated as safe.",
    state: "built",
    today: "Built with proposed numbers that you have not reviewed yet.",
  },
  {
    id: "strategy",
    name: "Strategy",
    job: "Matches each stock against approved rules. Every condition must be true.",
    state: "partly",
    today: "Matching is built. 23 NIFTY option cards are approved for paper trading only; no share rule is approved, none for money.",
  },
  {
    id: "risk",
    name: "Risk management",
    job: "Applies money limits and sets the quantity. It can always say no.",
    state: "partly",
    today: "Limits and sizing are built. Some numbers still need your decision.",
  },
  {
    id: "execution",
    name: "Execution",
    job: "Handles orders and stop-losses and checks them against the broker.",
    state: "partly",
    today: "Works with a pretend broker only. It cannot send real orders.",
  },
];
