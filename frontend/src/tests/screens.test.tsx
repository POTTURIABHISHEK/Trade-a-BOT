/*
screens.test.tsx

WHAT IT DOES : Checks the safety behaviour of the screens.
WHY NEEDED   : A screen that hides an urgent trade, or pretends Stop worked, would be dangerous.
CHANGE IT    : when a screen's safety behaviour changes.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only).
RUN          : npm test   (in the frontend folder)

@vitest-environment jsdom
*/
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { App } from "../App";
import { indiaTime } from "../components/display";
import { SafePicture } from "../components/SafePicture";
import { StopPanel } from "../components/StopPanel";
import { isExpired, SuggestionCard } from "../components/SuggestionCard";
import { sampleSnapshot, SCENARIOS, type Scenario } from "../services/sampleData";
import { closingWords, liveStatus, minimumAmount } from "../components/IpoOpenNow";
import type { IpoScore } from "../types/ipoData";
import type { LongTermPaper } from "../types/longTermData";
import { AgentsPage } from "../pages/AgentsPage";
import { SystemPage } from "../pages/SystemPage";
import { AGENTS } from "../services/agentInfo";
import { MARKET_SECTIONS } from "../services/marketSections";
import { dashboardApi, type DashboardApi } from "../services/dashboardApi";
import { screenSnapshot, stopSource } from "../services/screenDataSource";
import type { SystemStatus } from "../types/screenData";

const text = () => document.body.textContent ?? "";
const go = (page: string) => {
  window.location.hash = page;
  fireEvent(window, new HashChangeEvent("hashchange"));
};

const REAL: SystemStatus = {
  stopOn: false,
  stopReason: null,
  download: { saved: 50, needed: 100, complete: false, stocksNotFound: 3, lastSavedAt: "2026-12-01T10:00:00+05:30" },
  strategyTest: "not_run",
  strategyTests: [],
  checkedAt: "2026-12-01T10:01:00+05:30",
};

/** A pretend Python side. */
function fakeApi(changes: Partial<DashboardApi> = {}): DashboardApi {
  return {
    isLoggedIn: async () => true,
    isOutdated: async () => false,
    logIn: async () => ({ done: true, message: "Logged in." }),
    logOut: async () => true,
    status: async () => REAL,
    stop: async () => ({ done: true, message: "Confirmed: Stop is on." }),
    resume: async () => ({ done: true, message: "Confirmed: Stop is off." }),
    longTermList: async () => ({ kind: "missing", message: "Long-term facts are not built yet." }),
    longTermPaper: async () => ({ kind: "missing", message: "Long-term paper trading has not run yet." }),
    longTermCompany: async () => ({ kind: "missing", message: "No saved facts for that share." }),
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

const openScreens = async (api = fakeApi()) => {
  render(<App api={api} />);
  await screen.findByRole("navigation");
};

beforeEach(() => {
  window.location.hash = "";
  vi.stubGlobal("fetch", () => {
    throw new Error("the screens must use the tool, not the network directly");
  });
});
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("an expired or unreadable time is marked do not use", () => {
  const s = sampleSnapshot("normal").decision.suggestions[0]!;
  expect(isExpired(s.expiresAt, s.expiresAt)).toBe(true);
  expect(isExpired("rubbish", s.madeAt)).toBe(true);
  expect(isExpired(s.expiresAt, "rubbish")).toBe(true);
  render(<SuggestionCard suggestion={s} now="2026-12-01T10:05:00+05:30" />);
  expect(text()).toContain("EXPIRED: do not use");
});

const safetyOf = (stopOn: boolean | null) => ({ ...sampleSnapshot("normal").safety, stopOn });

test("Stop shows only what Python confirms, and never changes the state by itself", async () => {
  const sent: string[] = [];
  const api = fakeApi({
    stop: async (reason) => {
      sent.push(reason);
      return { done: false, message: "NOT CONFIRMED. The tool did not answer." };
    },
  });
  render(<StopPanel safety={safetyOf(false)} source={stopSource(api, () => {})} />);
  fireEvent.change(screen.getByRole("textbox"), { target: { value: "look first" } });
  fireEvent.click(screen.getByRole("button", { name: "Stop new trades" }));
  expect((await screen.findByRole("alert")).textContent).toContain("NOT CONFIRMED");
  expect(sent).toEqual(["look first"]);
  expect(text()).toContain("Stop is off");
});

test("resume needs a reason and the exact word", () => {
  render(<StopPanel safety={safetyOf(true)} source={stopSource(fakeApi(), () => {})} />);
  const button = screen.getByRole<HTMLButtonElement>("button", { name: "Resume" });
  const [reason, word] = screen.getAllByRole("textbox") as [HTMLElement, HTMLElement];
  fireEvent.change(word, { target: { value: "RESUME" } });
  expect(button.disabled).toBe(true);
  fireEvent.change(reason, { target: { value: "checked" } });
  fireEvent.change(word, { target: { value: "resume" } });
  expect(button.disabled).toBe(true);
  fireEvent.change(word, { target: { value: "RESUME" } });
  expect(button.disabled).toBe(false);
});

test("a Stop switch that cannot be read counts as stopped", () => {
  render(<StopPanel safety={safetyOf(null)} source={stopSource(fakeApi(), () => {})} />);
  expect(text()).toContain("treat as stopped");
});

test("the Stop state comes from Python; no answer means not known", () => {
  expect(screenSnapshot(REAL).safety.stopOn).toBe(false);
  expect(screenSnapshot({ ...REAL, stopOn: true }).safety.stopOn).toBe(true);
  expect(screenSnapshot(null).safety.stopOn).toBeNull();
});

test("when the tool stops answering, every screen says so", async () => {
  await openScreens(fakeApi({ status: async () => null }));
  await screen.findByText(/nothing real on these screens can be trusted/);
  expect(text()).toContain("Stop is on or cannot be read");
});

test("nothing is shown before login", async () => {
  render(<App api={fakeApi({ isLoggedIn: async () => false })} />);
  await screen.findByRole("button", { name: "Log in" });
  expect(text()).not.toContain("SAMPLE-");
  expect(screen.queryByRole("navigation")).toBeNull();
});

test("a wrong password stays on login with the reason; the right one opens the screens", async () => {
  const api = fakeApi({
    isLoggedIn: async () => false,
    logIn: async (word) =>
      word === "right" ? { done: true, message: "" } : { done: false, message: "Wrong password." },
  });
  render(<App api={api} />);
  const type = async (word: string) => {
    fireEvent.change(await screen.findByLabelText("Password"), { target: { value: word } });
    fireEvent.click(screen.getByRole("button", { name: "Log in" }));
  };
  await type("wrong");
  expect((await screen.findByRole("alert")).textContent).toBe("Wrong password.");
  expect(screen.queryByRole("navigation")).toBeNull();
  await type("right");
  await screen.findByRole("navigation");
});

test("an empty password gets a hint and is not sent, so it is not a wrong try", async () => {
  const sent: string[] = [];
  render(
    <App
      api={fakeApi({
        isLoggedIn: async () => false,
        logIn: async (word) => (sent.push(word), { done: false, message: "Wrong password." }),
      })}
    />,
  );
  fireEvent.click(await screen.findByRole("button", { name: "Log in" }));
  expect((await screen.findByRole("alert")).textContent).toBe("Type your password first.");
  expect(sent).toEqual([]);
});

test("an ended login and Log out both return to login", async () => {
  render(<App api={fakeApi({ status: async () => "logged_out" })} />);
  await screen.findByRole("button", { name: "Log in" });
  cleanup();
  await openScreens();
  fireEvent.click(screen.getByRole("button", { name: "Log out" }));
  await screen.findByRole("button", { name: "Log in" });
});

test("a Log out the tool did not confirm is not claimed", async () => {
  await openScreens(fakeApi({ logOut: async () => false }));
  fireEvent.click(screen.getByRole("button", { name: "Log out" }));
  await screen.findByText(/NOT logged out/);
  expect(screen.getByRole("navigation")).toBeTruthy();
});

test("when nothing answers, no request is reported as done", async () => {
  expect(await dashboardApi.isLoggedIn()).toBeNull();
  expect(await dashboardApi.status()).toBeNull();
  expect((await dashboardApi.stop("x")).done).toBe(false);
  expect(await dashboardApi.logOut()).toBe(false);
});

test("a reply that does not confirm the new Stop state is not reported as done", async () => {
  vi.stubGlobal("fetch", async () => new Response(JSON.stringify({ stopOn: false }), { status: 200 }));
  expect((await dashboardApi.stop("x")).done).toBe(false);
});

test("System shows real progress and warns when the download has gone quiet", () => {
  render(<SystemPage status={REAL} />);
  expect(text()).toContain("50 of 100 (50%)");
  expect(text()).not.toContain("may have stopped");
  cleanup();
  render(<SystemPage status={{ ...REAL, checkedAt: "2026-12-01T10:30:00+05:30" }} />);
  expect(text()).toContain("may have stopped");
  cleanup();
  render(<SystemPage status={{ ...REAL, download: null, strategyTest: null }} />);
  expect(text()).toContain("NOT KNOWN");
});

test("the 3D page says it is only a picture, and still works when 3D cannot be drawn", async () => {
  render(<AgentsPage moving={false} />);
  expect(text()).toContain("Picture of the design only");
  await waitFor(() => expect(text()).toContain("cannot draw the 3D picture"), { timeout: 8000 });
  expect(AGENTS).toHaveLength(7);
  fireEvent.click(screen.getByRole("button", { name: "News intelligence" }));
  expect(text()).toContain("Partly built");
  expect(text()).toContain("only veto a new paper entry");
  fireEvent.click(screen.getByRole("button", { name: "Execution" }));
  expect(text()).toContain("cannot send real orders");
});

test("movement can be switched off", async () => {
  await openScreens();
  const button = screen.getByRole("button", { name: /Motion:/ });
  const before = document.documentElement.dataset["motion"];
  fireEvent.click(button);
  expect(document.documentElement.dataset["motion"]).not.toBe(before);
});

test("all five market sections are in the menu, say their true state and give no suggestion", async () => {
  await openScreens();
  expect(Object.keys(MARKET_SECTIONS)).toHaveLength(5);
  for (const [page, section] of Object.entries(MARKET_SECTIONS)) {
    go(page);
    await screen.findByRole("heading", { level: 1, name: section.title });
    expect(screen.getByRole("navigation").textContent).toContain(section.title);
    const shown = document.querySelector("main")?.textContent ?? "";
    expect(shown).toContain(section.state);
    expect(shown).toContain("No suggestions");
    // Long term shows measured facts from saved files (see longTerm.test.tsx); the others show none
    if (page !== "longterm" && page !== "ipo") expect(shown).toContain("shows no market figures");
    expect(shown).not.toContain("SAMPLE-");
  }
});

test("History does not invent a test result", async () => {
  await openScreens();
  go("history");
  await screen.findByRole("heading", { level: 1, name: "History" });
  expect(text()).toContain("Not tested yet");
  expect(text()).not.toContain("Passed the");
});

test("History shows the real result of every version, the same as System", async () => {
  const tests: SystemStatus["strategyTests"] = [
    { version: "orb-in-1", state: "failed", trades: 1889, profit: -99209.46, finishedAt: "2026-11-30T00:02:07+05:30", current: false },
    { version: "orb-in-2", state: "not_run", trades: null, profit: null, finishedAt: null, current: true },
  ];
  render(<App api={fakeApi({ status: async () => ({ ...REAL, strategyTest: "not_run", strategyTests: tests }) })} />);
  await screen.findByRole("navigation");
  go("history");
  await screen.findByText(/orb-in-1/);
  expect(text()).toContain("Failed its test: never used");
  expect(text()).toContain("-Rs 99,209");
  expect(text()).toContain("No real money was lost");
  expect(text()).toMatch(/orb-in-2\) - current rules.*Not tested yet/);
});

test("an old running tool is named, not shown as fine", async () => {
  render(<App api={fakeApi({ isOutdated: async () => true })} />);
  expect(await screen.findByText(/OLD VERSION RUNNING/)).toBeTruthy();
});

test("a sample limit that is full is shown as blocking", () => {
  for (const scenario of Object.keys(SCENARIOS) as Scenario[]) {
    for (const line of sampleSnapshot(scenario).safety.limits) {
      if (/^\d+$/.test(line.limit)) expect(line.blocking, line.name).toBe(Number(line.now) >= Number(line.limit));
    }
  }
});

test("times are written in India time", () => {
  expect(indiaTime("2026-12-01T04:30:00Z")).toContain("10:00:00");
  expect(indiaTime("rubbish")).toBe("time not known");
});

test("a picture that crashes leaves the rest of the screen standing", () => {
  const Broken = (): never => {
    throw new Error("made-up picture failure");
  };
  const quiet = vi.spyOn(console, "error").mockImplementation(() => {});
  render(
    <>
      <p>URGENT WARNING</p>
      <SafePicture>
        <Broken />
      </SafePicture>
    </>,
  );
  expect(text()).toContain("URGENT WARNING");
  expect(text()).toContain("The picture failed to load");
  quiet.mockRestore();
});

const IPO = (extra: Partial<IpoScore>): IpoScore =>
  ({ folder: "x", company: "Made Up Ltd", board: "SME", status: "Upcoming", priceBand: "Rs 175 - Rs 180", lot: 800,
    openDate: "2026-12-01", closeDate: "2026-12-03", listingDate: "2026-12-08", issueSizeCrore: 54, objective: "", scoredOn: "",
    summary: "", sources: [], total: 1, assessed: 3, bestTotal: 100, state: "Quick", rating: null, decision: "AVOID", reason: "",
    worstCaseRating: "Worst", bestCaseRating: "Excellent", longTermView: null, listingView: null, groups: [], metrics: [],
    redFlags: [], unknownRedFlags: [], pros: [], cons: [], scoredBy: "Code rules", pageStrengths: [], pageRisks: [],
    cardSubscription: "", inLiveList: true, subscription: "", liveSources: [], ...extra }) as IpoScore;

test("open-to-apply comes from the bidding dates, with days left and the smallest bid", () => {
  const ipo = IPO({});
  expect(liveStatus(ipo, "2026-11-30")).toBe("soon");
  expect(liveStatus(ipo, "2026-12-01")).toBe("open");
  expect(liveStatus(ipo, "2026-12-03")).toBe("open");
  expect(liveStatus(ipo, "2026-12-04")).toBe("closed");
  expect(liveStatus(ipo, "2026-12-08")).toBe("listed");
  expect(closingWords(ipo, "2026-12-03").text).toBe("Closes TODAY");
  expect(closingWords(ipo, "2026-12-02").text).toBe("Closes tomorrow");
  expect(closingWords(ipo, "2026-12-01").text).toBe("Closes in 2 days");
  expect(minimumAmount(ipo)).toBe(144000);
  expect(minimumAmount(IPO({ priceBand: "" }))).toBeNull();
  expect(minimumAmount(IPO({ priceBand: "Rs 1,114", lot: 10 }))).toBe(11140);
});

const PAPER: LongTermPaper = {
  paperOnly: true, madeAt: "2026-12-02T20:00", rule: "ramom top 10", capital: 100000, start: "2026-11-30",
  newestPrices: "2026-12-02", status: "running", message: "Judge it after 3 years.", firstBuyDay: "2026-11-30",
  value: 98000, change: -0.02, niftyChange: 0.01, closed: 0, won: 0,
  open: [{ slot: 1, share: "AAA", boughtOn: "2026-11-30", buyPrice: 100, lastPrice: 98, lastDay: "2026-12-02", change: -0.02, sellFrom: "May 2027" }],
  empty: [], history: [{ day: "2026-11-30", action: "BUY", share: "AAA", price: 100, money: 9970, change: null, why: "month-end momentum pick" }],
};

test("Today shows only real data: open IPOs highlighted, paper money, intraday off, no sample", async () => {
  const today = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Kolkata" }).format(new Date());
  const ipos = { builtAt: "", problems: [], liveFetchedAt: "", refresh: null,
    ipos: [IPO({ company: "Open Co", openDate: today, closeDate: today, listingDate: "2099-01-01" }),
      IPO({ folder: "y", company: "Later Co", openDate: "2099-01-01", closeDate: "2099-01-03", listingDate: "2099-01-08" })] };
  await openScreens(fakeApi({ ipoList: async () => ({ kind: "ok", data: ipos }), longTermPaper: async () => ({ kind: "ok", data: PAPER }) }));
  await screen.findByText("Open Co");
  expect(text()).toContain("OPEN NOW");
  expect(text()).toContain("Closes TODAY");
  expect(text()).not.toContain("Later Co");
  expect(text()).toContain("Rs 98,000");
  expect(text()).toContain("No intraday suggestions are made");
  expect(text()).not.toMatch(/SAMPLE/);
});

test("no screen shows made-up trades or the sample banner", async () => {
  await openScreens(fakeApi({ longTermPaper: async () => ({ kind: "ok", data: PAPER }) }));
  for (const page of ["today", "trades", "safety", "history"]) {
    go(page);
    await screen.findByRole("heading", { level: 1 });
    expect(text()).not.toMatch(/SAMPLE/);
  }
  go("trades");
  await screen.findByText("AAA");
  expect(text()).toContain("Paper only");
  expect(text()).toContain("-2.0%");
});

test("Stop on is shown on every screen", async () => {
  await openScreens(fakeApi({ status: async () => ({ ...REAL, stopOn: true, stopReason: "checking" }) }));
  await screen.findByText(/no new trades/);
  for (const page of ["today", "trades", "safety", "history"]) {
    go(page);
    expect(text()).toContain("no new trades");
  }
});

const WATCH = {
  last_attempt: "2026-12-01T10:00:00+05:30",
  last_success: "2026-12-01T10:00:00+05:30",
  new_last: 4,
  new_today: 37,
  feeds_total: 11,
  feeds_failed: 0,
  problems: {},
  interval_minutes: 5,
};

test("the System screen says news is collecting only when a feed was read lately", () => {
  render(<SystemPage status={{ ...REAL, newsWatch: WATCH }} />);
  expect(text()).toContain("Collecting");
  expect(text()).not.toContain("NOT COLLECTING");
  expect(text()).toContain("New headlines today37");
  expect(text()).toContain("Reads again every5 minutes");
});

test("the System screen says some feeds are failing and names them", () => {
  render(<SystemPage status={{ ...REAL, newsWatch: { ...WATCH, feeds_failed: 2, problems: { RBI: "replied 503" } } }} />);
  expect(text()).toContain("Collecting, some feeds failing");
  expect(text()).toContain("RBI: replied 503");
  expect(text()).toContain("2 of 11");
});

test("the System screen says NOT COLLECTING when nothing was read for three rounds, or ever", () => {
  render(<SystemPage status={{ ...REAL, checkedAt: "2026-12-01T10:16:00+05:30", newsWatch: WATCH }} />);
  expect(text()).toContain("NOT COLLECTING");
  cleanup();
  render(<SystemPage status={{ ...REAL, newsWatch: { ...WATCH, last_success: null } }} />);
  expect(text()).toContain("NOT COLLECTING");
  expect(text()).toContain("never");
});

test("with no news watcher the System screen says not known, never that news is collected", () => {
  render(<SystemPage status={{ ...REAL, newsWatch: null }} />);
  expect(text()).toContain("NOT KNOWN: the news watcher has not run here");
  cleanup();
  render(<SystemPage status={REAL} />);                                              // an old tool sends nothing at all
  expect(text()).toContain("NOT KNOWN: the news watcher has not run here");
});

test("every agent on the 3D screen says what is built in words that match the code", () => {
  render(<AgentsPage moving={false} />);
  const said = (name: string) => {
    fireEvent.click(screen.getByRole("button", { name }));
    return text();
  };
  expect(said("Market data")).toContain("downloads NSE's daily files by itself");
  expect(said("News intelligence")).toContain("around the clock");
  expect(said("Risk management")).toContain("Money plan");
  expect(said("Master orchestrator")).toContain("Timers inside the dashboard server");
});
