/*
dashboardApi.ts

WHAT IT DOES : Sends the screens' requests to the Python tool on this PC: log in, status, Stop and resume, and
               reading the saved long-term facts, long-term paper trading and IPO ratings, starting a
               long-term PAPER trading run, and reading, checking and changing the owner's money plan.
WHY NEEDED   : One place handles failures, so no screen ever treats a missing answer as success.
CHANGE IT    : when Python gains a new request.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8). It talks only to the address the screens came from.
*/
import type { CapitalCheck, CapitalReply, CapitalState, Plan } from "../types/capitalData";
import type { IpoList } from "../types/ipoData";
import type { LongTermAnswer, LongTermCompany, LongTermList, LongTermPaper, PaperRunState } from "../types/longTermData";
import type { SystemStatus } from "../types/screenData";

export interface RequestResult {
  done: boolean; // true only when Python confirmed it
  message: string;
}

export interface DashboardApi {
  isLoggedIn(): Promise<boolean | null>; // null: the tool cannot be reached
  isOutdated(): Promise<boolean>; // true: the code or screens changed after the tool started, so restart it
  logIn(password: string): Promise<RequestResult>;
  logOut(): Promise<boolean>;
  status(): Promise<SystemStatus | "logged_out" | null>;
  stop(reason: string): Promise<RequestResult>;
  resume(reason: string, confirm: string): Promise<RequestResult>;
  longTermList(): Promise<LongTermAnswer<LongTermList>>;
  longTermCompany(symbol: string): Promise<LongTermAnswer<LongTermCompany>>;
  longTermPaper(): Promise<LongTermAnswer<LongTermPaper>>;
  paperRunState(): Promise<LongTermAnswer<PaperRunState>>;
  paperRun(): Promise<RequestResult>; // starts a long-term PAPER trading run (never an order)
  ipoList(): Promise<LongTermAnswer<IpoList>>;
  ipoRefresh(): Promise<RequestResult>;
  capital(): Promise<LongTermAnswer<CapitalState>>; // the owner's money plan
  capitalCheck(plan: Plan): Promise<LongTermAnswer<CapitalCheck>>; // judges a plan; saves nothing
  capitalChange(action: "save" | "switch" | "delete" | "move", fields: Record<string, string>): Promise<CapitalReply>;
}

const NO_ANSWER = "The tool did not answer. Check that its black window is open.";

async function call(path: string, body?: Record<string, string>) {
  try {
    const reply = await fetch(path, {
      method: body ? "POST" : "GET",
      headers: body ? { "Content-Type": "application/json" } : undefined,
      body: body ? JSON.stringify(body) : undefined,
      signal: AbortSignal.timeout(8000),
    });
    return { status: reply.status, data: (await reply.json()) as Record<string, unknown> };
  } catch {
    return null;
  }
}

async function read<T>(path: string): Promise<LongTermAnswer<T>> {
  const reply = await call(path);
  if (!reply) return { kind: "no_answer" };
  if (reply.status === 401) return { kind: "logged_out" };
  if (reply.status !== 200) return { kind: "missing", message: String(reply.data["message"] ?? "Not found.") };
  return { kind: "ok", data: reply.data as unknown as T };
}

async function change(path: string, body: Record<string, string>, stopWanted: boolean): Promise<RequestResult> {
  const reply = await call(path, body);
  if (!reply) return { done: false, message: `NOT CONFIRMED. ${NO_ANSWER} For real trades, use your broker's app.` };
  if (reply.status !== 200 || reply.data["stopOn"] !== stopWanted)
    return { done: false, message: `NOT DONE. ${String(reply.data["message"] ?? "Python did not confirm it.")}` };
  return {
    done: true,
    message: stopWanted
      ? "Confirmed: Stop is on. This tool will allow no new entries. It has not touched your broker."
      : "Confirmed: Stop is off.",
  };
}

export const dashboardApi: DashboardApi = {
  async isLoggedIn() {
    const reply = await call("/api/session");
    return reply?.status === 200 ? reply.data["loggedIn"] === true : null;
  },
  async isOutdated() {
    const reply = await call("/api/session");
    // an old tool does not send "outdated" at all: that also means it must be restarted
    return reply?.status === 200 && reply.data["outdated"] !== false;
  },
  async logIn(password) {
    const reply = await call("/api/login", { password });
    if (!reply) return { done: false, message: NO_ANSWER };
    return reply.status === 200
      ? { done: true, message: "Logged in." }
      : { done: false, message: String(reply.data["message"] ?? "Not logged in.") };
  },
  async logOut() {
    const reply = await call("/api/logout", {});
    return reply?.status === 200 || reply?.status === 401;
  },
  async status() {
    const reply = await call("/api/status");
    if (!reply) return null;
    if (reply.status === 401) return "logged_out";
    return reply.status === 200 ? (reply.data as unknown as SystemStatus) : null;
  },
  stop: (reason) => change("/api/stop", { reason }, true),
  resume: (reason, confirm) => change("/api/resume", { reason, confirm }, false),
  longTermList: () => read<LongTermList>("/api/longterm/list"),
  longTermCompany: (symbol) => read<LongTermCompany>(`/api/longterm/company?symbol=${encodeURIComponent(symbol)}`),
  longTermPaper: () => read<LongTermPaper>("/api/longterm/paper"),
  ipoList: () => read<IpoList>("/api/ipo/list"),
  capital: () => read<CapitalState>("/api/capital"),
  async capitalCheck(plan) {
    const reply = await call("/api/capital/check", { plan: JSON.stringify(plan) });
    if (!reply) return { kind: "no_answer" };
    if (reply.status === 401) return { kind: "logged_out" };
    if (reply.status !== 200) return { kind: "missing", message: String(reply.data["message"] ?? "Not checked.") };
    return { kind: "ok", data: reply.data as unknown as CapitalCheck };
  },
  async capitalChange(action, fields) {
    const reply = await call(`/api/capital/${action}`, fields);
    if (!reply) return { done: false, message: `NOT DONE. ${NO_ANSWER}`, problems: [], state: null };
    if (reply.status === 200) return { done: true, message: "Done.", problems: [], state: reply.data as unknown as CapitalState };
    const problems = Array.isArray(reply.data["problems"]) ? reply.data["problems"].map(String) : [];
    return { done: false, message: `NOT DONE. ${String(reply.data["message"] ?? "Python did not confirm it.")}`, problems, state: null };
  },
  paperRunState: () => read<PaperRunState>("/api/longterm/paperrun"),
  async paperRun() {
    const reply = await call("/api/longterm/paperrun", {});
    if (!reply) return { done: false, message: NO_ANSWER };
    return { done: reply.data["started"] === true, message: String(reply.data["message"] ?? "Not started.") };
  },
  async ipoRefresh() {
    const reply = await call("/api/ipo/refresh", {});
    if (!reply) return { done: false, message: NO_ANSWER };
    return { done: reply.data["started"] === true, message: String(reply.data["message"] ?? "Not started.") };
  },
};
