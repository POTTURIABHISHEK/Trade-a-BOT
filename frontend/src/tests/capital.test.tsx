/*
capital.test.tsx

WHAT IT DOES : Checks the Money plan screen: every number is the owner's to type, what Python blocks cannot be saved,
               a warning is kept only with a typed reason, a save is shown as done only when Python confirms it, and a
               missing or silent Python side is never shown as a plan.
WHY NEEDED   : A plan that looked saved when it was not, or a blocked plan that could be saved, would give the wrong
               limits to the tool.
CHANGE IT    : when the Money plan screen's behaviour changes.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (4 Dec 2026). Uses made-up figures and a pretend Python side.
RUN          : npm test   (in the frontend folder)

@vitest-environment jsdom
*/
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import { CapitalPage, rs } from "../pages/CapitalPage";
import type { DashboardApi } from "../services/dashboardApi";
import type { Bucket, CapitalCheck, CapitalState, Plan } from "../types/capitalData";

afterEach(cleanup);
const text = () => document.body.textContent ?? "";

const bucket = (id: string, name: string, extra: Partial<Bucket> = {}): Bucket => ({
  id, name, on: false, mode: "PAPER", amount: { mode: "rupees", value: 0 }, max_trade: null, day_loss: null,
  month_loss: null, pause_fall_percent: null, profit: "stay", note: "", ...extra,
});
const PLAN: Plan = {
  total: 0, reserve: { mode: "rupees", value: 0 }, borrowed: false, acknowledged: {},
  buckets: [bucket("longterm", "Long term"), bucket("fno", "F&O"), bucket("intraday", "Intraday"),
    bucket("shortterm", "Short term"), bucket("ipo", "IPO")],
};
const FIGURES = { total: "0.00", reserve: "0.00", allocated: "0.00", unallocated: "0.00", buckets: {} };
const STATE: CapitalState = {
  saved: false, active: null, names: [], plan: PLAN, blocks: [], warnings: [], figures: FIGURES, used: {}, log: [],
  segments: [],
};
const CLEAN: CapitalCheck = { blocks: [], warnings: [], figures: FIGURES };

type Sent = { action: string; fields: Record<string, string> };

function api(changes: Partial<DashboardApi> = {}): DashboardApi {
  return {
    isLoggedIn: async () => true, isOutdated: async () => false, logIn: async () => ({ done: true, message: "" }),
    logOut: async () => true, status: async () => null, stop: async () => ({ done: false, message: "" }),
    resume: async () => ({ done: false, message: "" }), longTermList: async () => ({ kind: "no_answer" }),
    longTermPaper: async () => ({ kind: "no_answer" }), longTermCompany: async () => ({ kind: "no_answer" }),
    ipoList: async () => ({ kind: "no_answer" }), ipoRefresh: async () => ({ done: false, message: "" }),
    paperRunState: async () => ({ kind: "no_answer" }), paperRun: async () => ({ done: false, message: "" }),
    capital: async () => ({ kind: "ok", data: STATE }),
    capitalCheck: async () => ({ kind: "ok", data: CLEAN }),
    capitalChange: async () => ({ done: false, message: "NOT DONE. Not set up.", problems: [], state: null }),
    ...changes,
  };
}

test("the plan proposes nothing: every bucket starts off at zero and every number is typed by the owner", async () => {
  render(<CapitalPage api={api()} onLoggedOut={() => {}} />);
  expect(await screen.findByText("Money plan")).toBeTruthy();
  for (const name of ["Long term", "F&O", "Intraday", "Short term", "IPO"]) {
    expect((screen.getByLabelText(`${name} on`) as HTMLInputElement).checked).toBe(false);
    expect((screen.getByLabelText(`${name} amount`) as HTMLInputElement).value).toBe("0");
  }
  expect(text()).toContain("You decide every number");
  expect(text()).toContain("Real mode cannot be chosen yet");
});

test("typing in the plan asks Python to check it, and shows Python's figures", async () => {
  const asked: Plan[] = [];
  const checked = api({
    capitalCheck: async (plan) => {
      asked.push(plan);
      return { kind: "ok", data: { ...CLEAN, figures: { ...FIGURES, total: "300000.00", unallocated: "300000.00" } } };
    },
  });
  render(<CapitalPage api={checked} onLoggedOut={() => {}} />);
  fireEvent.change(await screen.findByLabelText("Total"), { target: { value: "300000" } });
  await waitFor(() => expect(asked.at(-1)?.total).toBe("300000"));
  await waitFor(() => expect(screen.getByLabelText("Sums").textContent).toContain("Rs 3,00,000"));
});

test("what Python blocks is shown, and the plan cannot be saved", async () => {
  const blocked = api({
    capitalCheck: async () => ({ kind: "ok", data: { ...CLEAN, blocks: ["The buckets add up to Rs 5,000.00 more than the total."] } }),
  });
  render(<CapitalPage api={blocked} onLoggedOut={() => {}} />);
  fireEvent.change(await screen.findByLabelText("Total"), { target: { value: "1" } });
  expect((await screen.findByRole("alert")).textContent).toContain("CANNOT SAVE: The buckets add up to Rs 5,000.00 more");
  expect((screen.getByText("Save plan") as HTMLButtonElement).disabled).toBe(true);
});

test("a warning is kept only with a typed reason, and the reason is sent with the plan", async () => {
  const sent: Sent[] = [];
  const warned = api({
    capitalCheck: async () => ({
      kind: "ok",
      data: { ...CLEAN, warnings: [{ code: "no_rule:intraday", text: "Intraday: no rule has passed its test here yet." }] },
    }),
    capitalChange: async (action, fields) => {
      sent.push({ action, fields });
      return { done: true, message: "Done.", problems: [], state: { ...STATE, saved: true, active: "Normal", names: ["Normal"] } };
    },
  });
  render(<CapitalPage api={warned} onLoggedOut={() => {}} />);
  fireEvent.click(await screen.findByLabelText("Intraday on"));
  const save = await screen.findByText("Save plan");
  await screen.findByText(/Warning: Intraday: no rule has passed/);
  expect((save as HTMLButtonElement).disabled).toBe(true);                       // no reason typed yet
  fireEvent.change(screen.getByLabelText("Reason to keep: no_rule:intraday"), { target: { value: "paper only" } });
  await waitFor(() => expect((save as HTMLButtonElement).disabled).toBe(false));
  fireEvent.change(screen.getByLabelText("Reason"), { target: { value: "first plan" } });
  fireEvent.click(save);
  await waitFor(() => expect(sent).toHaveLength(1));
  const plan = JSON.parse(sent[0]!.fields["plan"]!) as Plan;
  expect(sent[0]!.action).toBe("save");
  expect(sent[0]!.fields["reason"]).toBe("first plan");
  expect(plan.buckets.find((b) => b.id === "intraday")?.on).toBe(true);
  expect(plan.acknowledged["no_rule:intraday"]).toBe("paper only");
  expect(await screen.findByText("Done: Python confirmed it.")).toBeTruthy();
});

test("a save Python did not confirm is shown as NOT DONE with its reasons", async () => {
  const refused = api({
    capitalChange: async () => ({ done: false, message: "NOT DONE. The plan was NOT saved.", problems: ["F&O is off."], state: null }),
  });
  render(<CapitalPage api={refused} onLoggedOut={() => {}} />);
  fireEvent.change(await screen.findByLabelText("Total"), { target: { value: "10" } });
  const save = screen.getByText("Save plan");
  await waitFor(() => expect((save as HTMLButtonElement).disabled).toBe(false));
  fireEvent.click(save);
  expect((await screen.findByRole("status")).textContent).toContain("NOT DONE. The plan was NOT saved. F&O is off.");
});

test("buckets can be added and removed, and percent can be chosen for an amount", async () => {
  const asked: Plan[] = [];
  render(<CapitalPage api={api({ capitalCheck: async (p) => (asked.push(p), { kind: "ok", data: CLEAN }) })} onLoggedOut={() => {}} />);
  fireEvent.change(await screen.findByLabelText("New bucket name"), { target: { value: "Gold" } });
  fireEvent.click(screen.getByText("Add bucket"));
  expect(await screen.findByLabelText("Gold on")).toBeTruthy();
  fireEvent.change(screen.getByLabelText("Gold amount unit"), { target: { value: "percent" } });
  fireEvent.change(screen.getByLabelText("Gold amount"), { target: { value: "20" } });
  await waitFor(() => expect(asked.at(-1)?.buckets.find((b) => b.id === "gold")?.amount).toEqual({ mode: "percent", value: "20" }));
  fireEvent.click(screen.getByLabelText("Remove Gold"));
  await waitFor(() => expect(screen.queryByLabelText("Gold on")).toBeNull());
});

test("a limit can be left empty, and is sent as not set", async () => {
  const asked: Plan[] = [];
  render(<CapitalPage api={api({ capitalCheck: async (p) => (asked.push(p), { kind: "ok", data: CLEAN }) })} onLoggedOut={() => {}} />);
  const limit = await screen.findByLabelText("F&O month loss");
  fireEvent.change(limit, { target: { value: "30000" } });
  await waitFor(() => expect(asked.at(-1)?.buckets[1]?.month_loss).toEqual({ mode: "rupees", value: "30000" }));
  fireEvent.change(limit, { target: { value: "" } });
  await waitFor(() => expect(asked.at(-1)?.buckets[1]?.month_loss).toBeNull());
});

test("money moves only from a saved plan, with a reason, and Python's answer replaces the screen", async () => {
  const saved: CapitalState = { ...STATE, saved: true, active: "Normal", names: ["Normal"],
    plan: { ...PLAN, total: 100, buckets: PLAN.buckets.map((b) => (b.id === "fno" ? { ...b, on: true } : b)) } };
  const sent: Sent[] = [];
  render(<CapitalPage api={api({
    capital: async () => ({ kind: "ok", data: saved }),
    capitalChange: async (action, fields) => (sent.push({ action, fields }), { done: true, message: "Done.", problems: [], state: saved }),
  })} onLoggedOut={() => {}} />);
  const move = await screen.findByText("Move");
  expect((move as HTMLButtonElement).disabled).toBe(true);
  fireEvent.change(screen.getByLabelText("Move to"), { target: { value: "fno" } });
  fireEvent.change(screen.getByLabelText("Move amount"), { target: { value: "5000" } });
  expect((move as HTMLButtonElement).disabled).toBe(true);                        // no reason yet
  fireEvent.change(screen.getByLabelText("Move reason"), { target: { value: "more F&O" } });
  fireEvent.click(move);
  await waitFor(() => expect(sent).toEqual([{ action: "move", fields: { from: "reserve", to: "fno", amount: "5000", reason: "more F&O" } }]));
});

test("saved plans can be switched and the change log is shown", async () => {
  const two: CapitalState = { ...STATE, saved: true, active: "Normal", names: ["Careful", "Normal"],
    log: [{ at: "2026-12-04T10:00:00+05:30", action: "save", plan: "Normal", reason: "first plan", what_changed: "total: 0 -> 300000" }] };
  const sent: Sent[] = [];
  render(<CapitalPage api={api({
    capital: async () => ({ kind: "ok", data: two }),
    capitalChange: async (action, fields) => (sent.push({ action, fields }), { done: true, message: "Done.", problems: [], state: two }),
  })} onLoggedOut={() => {}} />);
  expect(await screen.findByText("total: 0 -> 300000")).toBeTruthy();
  fireEvent.click(screen.getByLabelText("Switch to Careful"));
  await waitFor(() => expect(sent[0]).toEqual({ action: "switch", fields: { name: "Careful", reason: "" } }));
  expect(screen.queryByLabelText("Switch to Normal")).toBeNull();                   // the active plan cannot be switched to or deleted
});

test("a missing plan store or a silent Python side is never shown as a plan", async () => {
  render(<CapitalPage api={api({ capital: async () => ({ kind: "missing", message: "The money plan is not set up here." }) })} onLoggedOut={() => {}} />);
  expect((await screen.findByRole("alert")).textContent).toContain("not set up here");
  cleanup();
  render(<CapitalPage api={api({ capital: async () => ({ kind: "no_answer" }) })} onLoggedOut={() => {}} />);
  expect((await screen.findByRole("alert")).textContent).toContain("did not answer");
  expect(screen.queryByLabelText("Total")).toBeNull();
});

test("a logged-out answer sends the owner back to login", async () => {
  let out = false;
  render(<CapitalPage api={api({ capital: async () => ({ kind: "logged_out" }) })} onLoggedOut={() => (out = true)} />);
  await waitFor(() => expect(out).toBe(true));
});

test("rupees are shown in Indian grouping, and an unknown figure is a dash, never zero", () => {
  expect(rs("300000.00")).toBe("Rs 3,00,000");
  expect(rs("1234.5")).toBe("Rs 1,234.5");
  expect(rs(null)).toBe("-");
  expect(rs(undefined)).toBe("-");
  expect(rs("abc")).toBe("-");
});
