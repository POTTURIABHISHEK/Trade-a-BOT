/*
CapitalPage.tsx

WHAT IT DOES : The Money plan screen: the owner types the total, a reserve and, for each bucket (F&O, intraday, long
               term, short term, IPO, or any he adds), its amount, mode, trade and loss limits and what happens to
               profit. Python checks every edit as it is typed: it blocks what does not add up and lists risks, each of
               which the owner may keep by typing a reason. Saves named plans, moves money between buckets, and shows
               the change log.
WHY NEEDED   : The owner decides every number (docs/CAPITAL_ALLOCATION_PLAN.md); the tool proposes none.
CHANGE IT    : when you want the money plan to show or ask for something else. The checks are in Python
               (src/abhi_trader/risk/capital_plan.py), never here.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (4 Dec 2026). A plan only limits what the tool may do: nothing here moves real money or sends an
               order. Money in open positions is not connected yet, so a move is limited by the bucket's amount only.
*/
import { useCallback, useEffect, useState } from "react";
import { Card } from "../components/display";
import type { DashboardApi } from "../services/dashboardApi";
import type { Bucket, CapitalCheck, CapitalState, Money, Plan } from "../types/capitalData";

const clone = <T,>(value: T): T => JSON.parse(JSON.stringify(value)) as T;
const same = (a: unknown, b: unknown) => JSON.stringify(a) === JSON.stringify(b);

/** Rupees as the owner reads them. "-" when Python did not send the figure. */
export function rs(figure: string | null | undefined): string {
  if (figure === null || figure === undefined) return "-";
  const number = Number(figure);
  return Number.isFinite(number) ? `Rs ${number.toLocaleString("en-IN", { maximumFractionDigits: 2 })}` : "-";
}

function MoneyField({ label, spec, onChange, optional = false }: {
  label: string;
  spec: Money | null;
  onChange: (next: Money | null) => void;
  optional?: boolean;
}) {
  const mode = spec?.mode ?? "rupees";
  const value = spec?.value ?? "";
  return (
    <span className="money-field">
      <select aria-label={`${label} unit`} value={mode} onChange={(e) => onChange({ mode: e.target.value as Money["mode"], value })}>
        <option value="rupees">Rs</option>
        <option value="percent">%</option>
      </select>
      <input
        aria-label={label}
        inputMode="decimal"
        value={String(value)}
        onChange={(e) => onChange(optional && e.target.value === "" ? null : { mode, value: e.target.value })}
      />
    </span>
  );
}

function newId(name: string, taken: string[]): string {
  const base = name.toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "").slice(0, 16) || "bucket";
  let id = base;
  for (let n = 2; taken.includes(id); n += 1) id = `${base}_${n}`;
  return id;
}

export function CapitalPage({ api, onLoggedOut }: { api: DashboardApi; onLoggedOut: () => void }) {
  const [saved, setSaved] = useState<CapitalState | null>(null);
  const [draft, setDraft] = useState<Plan | null>(null);
  const [report, setReport] = useState<CapitalCheck | null>(null);
  const [problem, setProblem] = useState("");
  const [name, setName] = useState("Normal");
  const [reason, setReason] = useState("");
  const [outcome, setOutcome] = useState<{ done: boolean; text: string; problems: string[] } | null>(null);
  const [newName, setNewName] = useState("");
  const [move, setMove] = useState({ from: "reserve", to: "", amount: "", why: "" });

  const take = useCallback((state: CapitalState) => {
    setSaved(state);
    setDraft(clone(state.plan));
    setName(state.active ?? "Normal");
  }, []);

  const load = useCallback(async () => {
    const answer = await api.capital();
    if (answer.kind === "logged_out") return onLoggedOut();
    if (answer.kind === "ok") {
      take(answer.data);
      setProblem("");
    } else setProblem(answer.kind === "missing" ? answer.message : "The tool did not answer. Check that its black window is open.");
  }, [api, onLoggedOut, take]);
  useEffect(() => void load(), [load]);

  // Python judges the plan as it is typed (nothing is saved by this)
  useEffect(() => {
    if (!draft) return;
    let current = true;
    const timer = window.setTimeout(async () => {
      const answer = await api.capitalCheck(draft);
      if (!current) return;
      if (answer.kind === "logged_out") onLoggedOut();
      else setReport(answer.kind === "ok" ? answer.data : null);
    }, 250);
    return () => {
      current = false;
      window.clearTimeout(timer);
    };
  }, [api, draft, onLoggedOut]);

  if (problem) return <><h1>Money plan</h1><p role="alert" className="reply not-done">{problem}</p></>;
  if (!draft || !saved) return <><h1>Money plan</h1><p className="note">Loading...</p></>;

  const dirty = !same(draft, saved.plan);
  const ack = draft.acknowledged;
  const unreasoned = (report?.warnings ?? []).filter((w) => !(ack[w.code] ?? "").trim());
  const canSave = report !== null && report.blocks.length === 0 && unreasoned.length === 0 && name.trim() !== "" && (dirty || !saved.saved);
  const edit = (change: (plan: Plan) => void) => {
    const next = clone(draft);
    change(next);
    setDraft(next);
    setOutcome(null);
  };
  const editBucket = (id: string, change: (bucket: Bucket) => void) =>
    edit((plan) => {
      const bucket = plan.buckets.find((b) => b.id === id);
      if (bucket) change(bucket);
    });
  const figures = report?.figures ?? saved.figures;

  const run = async (action: "save" | "switch" | "delete" | "move", fields: Record<string, string>) => {
    const reply = await api.capitalChange(action, fields);
    if (reply.state) {
      take(reply.state);
      setReason("");
      if (action === "move") setMove({ from: "reserve", to: "", amount: "", why: "" });
    }
    setOutcome({ done: reply.done, text: reply.done ? "Done: Python confirmed it." : reply.message, problems: reply.problems });
  };
  const places = [{ id: "reserve", name: "Reserve" }, ...saved.plan.buckets.filter((b) => b.on).map((b) => ({ id: b.id, name: b.name }))];

  return (
    <>
      <h1>Money plan</h1>
      <p className="note">
        You decide every number here. Python only checks that it adds up, warns about risks and enforces it. This plan limits what
        the tool may do; it does not move real money or send an order. Real mode cannot be chosen yet.
      </p>

      <Card title="Total and reserve">
        <div className="money-row">
          <label>
            Total to manage (Rs)
            <input aria-label="Total" inputMode="decimal" value={String(draft.total)} onChange={(e) => edit((p) => void (p.total = e.target.value))} />
          </label>
          <label>
            Reserve (never allocated)
            <MoneyField label="Reserve" spec={draft.reserve} onChange={(m) => edit((p) => void (p.reserve = m ?? { mode: "rupees", value: 0 }))} />
          </label>
          <label className="check">
            <input type="checkbox" checked={draft.borrowed} onChange={(e) => edit((p) => void (p.borrowed = e.target.checked))} />
            Borrowed money (leverage)
          </label>
        </div>
        <p className="money-sums" aria-label="Sums">
          Reserve {rs(figures?.reserve)} · In buckets {rs(figures?.allocated)} · Not allocated{" "}
          <strong className={figures && Number(figures.unallocated) < 0 ? "bad-text" : ""}>{rs(figures?.unallocated)}</strong> · Total {rs(figures?.total)}
        </p>
      </Card>

      <Card title="Buckets">
        <div className="table-wrap">
          <table className="money-table">
            <thead>
              <tr>
                <th>On</th><th>Name</th><th>Mode</th><th>Amount</th><th>Biggest trade</th><th>Day loss limit</th>
                <th>Month loss limit</th><th>Pause at fall %</th><th>Profit goes to</th><th>Note</th><th />
              </tr>
            </thead>
            <tbody>
              {draft.buckets.map((b) => (
                <tr key={b.id} className={b.on ? "" : "off"}>
                  <td><input type="checkbox" aria-label={`${b.name} on`} checked={b.on} onChange={(e) => editBucket(b.id, (x) => void (x.on = e.target.checked))} /></td>
                  <td><input aria-label={`${b.id} name`} value={b.name} onChange={(e) => editBucket(b.id, (x) => void (x.name = e.target.value))} /></td>
                  <td>
                    <select aria-label={`${b.name} mode`} value={b.mode} onChange={(e) => editBucket(b.id, (x) => void (x.mode = e.target.value as Bucket["mode"]))}>
                      <option value="PAPER">PAPER</option>
                      <option value="REAL">REAL</option>
                    </select>
                  </td>
                  <td>
                    <MoneyField label={`${b.name} amount`} spec={b.amount} onChange={(m) => editBucket(b.id, (x) => void (x.amount = m ?? { mode: "rupees", value: 0 }))} />
                    <small>{b.on ? `= ${rs(report?.figures?.buckets[b.id]?.amount)}` : "off"}</small>
                  </td>
                  <td><MoneyField optional label={`${b.name} biggest trade`} spec={b.max_trade} onChange={(m) => editBucket(b.id, (x) => void (x.max_trade = m))} /></td>
                  <td><MoneyField optional label={`${b.name} day loss`} spec={b.day_loss} onChange={(m) => editBucket(b.id, (x) => void (x.day_loss = m))} /></td>
                  <td><MoneyField optional label={`${b.name} month loss`} spec={b.month_loss} onChange={(m) => editBucket(b.id, (x) => void (x.month_loss = m))} /></td>
                  <td>
                    <input aria-label={`${b.name} pause fall`} inputMode="decimal" value={b.pause_fall_percent === null ? "" : String(b.pause_fall_percent)}
                      onChange={(e) => editBucket(b.id, (x) => void (x.pause_fall_percent = e.target.value === "" ? null : e.target.value))} />
                  </td>
                  <td>
                    <select aria-label={`${b.name} profit`} value={b.profit} onChange={(e) => editBucket(b.id, (x) => void (x.profit = e.target.value))}>
                      <option value="stay">stays here</option>
                      <option value="reserve">goes to reserve</option>
                      {draft.buckets.filter((o) => o.id !== b.id).map((o) => <option key={o.id} value={`bucket:${o.id}`}>goes to {o.name}</option>)}
                    </select>
                  </td>
                  <td><input aria-label={`${b.name} note`} value={b.note} onChange={(e) => editBucket(b.id, (x) => void (x.note = e.target.value))} /></td>
                  <td>
                    <button type="button" aria-label={`Remove ${b.name}`} disabled={draft.buckets.length <= 1}
                      onClick={() => edit((p) => void (p.buckets = p.buckets.filter((o) => o.id !== b.id).map((o) => (o.profit === `bucket:${b.id}` ? { ...o, profit: "stay" } : o))))}>
                      Remove
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="money-row">
          <input aria-label="New bucket name" placeholder="New bucket name (for example Gold)" value={newName} onChange={(e) => setNewName(e.target.value)} />
          <button type="button" disabled={newName.trim() === ""}
            onClick={() => {
              edit((p) => void p.buckets.push({ id: newId(newName, p.buckets.map((o) => o.id)), name: newName.trim().slice(0, 30), on: false, mode: "PAPER",
                amount: { mode: "rupees", value: 0 }, max_trade: null, day_loss: null, month_loss: null, pause_fall_percent: null, profit: "stay", note: "" }));
              setNewName("");
            }}>
            Add bucket
          </button>
        </div>
        <p className="note">
          Limits are of the bucket (Rs or %). A limit stops NEW entries only; nothing is sold by it. Money in open positions is not
          connected yet, so Used and Free are not shown.
        </p>
      </Card>

      {report && (report.blocks.length > 0 || report.warnings.length > 0) && (
        <Card title="Checks" tone={report.blocks.length ? "urgent" : undefined}>
          {report.blocks.map((text) => <p key={text} role="alert" className="reply not-done">CANNOT SAVE: {text}</p>)}
          {report.warnings.map((w) => (
            <label key={w.code} className="money-warning">
              <span>Warning: {w.text}</span>
              <input aria-label={`Reason to keep: ${w.code}`} placeholder="Type why you keep this" value={ack[w.code] ?? ""}
                onChange={(e) => edit((p) => void (p.acknowledged[w.code] = e.target.value))} />
            </label>
          ))}
        </Card>
      )}

      <Card title="Save">
        <div className="money-row">
          <label>
            Plan name
            <input aria-label="Plan name" value={name} onChange={(e) => setName(e.target.value)} />
          </label>
          <label>
            Reason for this change (kept in the log)
            <input aria-label="Reason" value={reason} onChange={(e) => setReason(e.target.value)} />
          </label>
          <button type="button" className="primary inline" disabled={!canSave} onClick={() => void run("save", { name: name.trim(), plan: JSON.stringify(draft), reason })}>
            Save plan
          </button>
          <button type="button" disabled={!dirty} onClick={() => { setDraft(clone(saved.plan)); setOutcome(null); }}>Undo edits</button>
        </div>
        {outcome && (
          <p role="status" className={`reply ${outcome.done ? "" : "not-done"}`}>
            {outcome.text}{outcome.problems.map((x) => ` ${x}`)}
          </p>
        )}
      </Card>

      <Card title="Move money">
        {dirty && <p className="note">Save your edits first: money moves in the saved plan.</p>}
        <div className="money-row">
          <label>From
            <select aria-label="Move from" value={move.from} onChange={(e) => setMove({ ...move, from: e.target.value })}>
              {places.map((o) => <option key={o.id} value={o.id}>{o.name}</option>)}
            </select>
          </label>
          <label>To
            <select aria-label="Move to" value={move.to} onChange={(e) => setMove({ ...move, to: e.target.value })}>
              <option value="">Choose</option>
              {places.filter((o) => o.id !== move.from).map((o) => <option key={o.id} value={o.id}>{o.name}</option>)}
            </select>
          </label>
          <label>Rs
            <input aria-label="Move amount" inputMode="decimal" value={move.amount} onChange={(e) => setMove({ ...move, amount: e.target.value })} />
          </label>
          <label>Why
            <input aria-label="Move reason" value={move.why} onChange={(e) => setMove({ ...move, why: e.target.value })} />
          </label>
          <button type="button" disabled={dirty || !saved.saved || move.to === "" || move.amount === "" || move.why.trim() === ""}
            onClick={() => void run("move", { from: move.from, to: move.to, amount: move.amount, reason: move.why })}>
            Move
          </button>
        </div>
      </Card>

      <Card title="Saved plans">
        {saved.names.length === 0 ? <p className="note">No plan is saved yet. Until one is saved, no new entry is allowed by the plan.</p> : (
          <ul className="plain-list">
            {saved.names.map((n) => (
              <li key={n}>
                <strong>{n}</strong> {n === saved.active ? "(active)" : ""}
                {n !== saved.active && (
                  <>
                    <button type="button" aria-label={`Switch to ${n}`} onClick={() => void run("switch", { name: n, reason })}>Switch to it</button>
                    <button type="button" aria-label={`Delete ${n}`} onClick={() => void run("delete", { name: n, reason })}>Delete</button>
                  </>
                )}
              </li>
            ))}
          </ul>
        )}
        <p className="note">Switching and deleting use the reason typed under Save.</p>
      </Card>

      <Card title="Change log">
        {saved.log.length === 0 ? <p className="note">Nothing has been changed yet.</p> : (
          <div className="table-wrap">
            <table>
              <thead><tr><th>When</th><th>What</th><th>Plan</th><th>Reason</th><th>Changed</th></tr></thead>
              <tbody>
                {saved.log.map((row) => (
                  <tr key={`${row.at}${row.action}${row.plan}`}>
                    <td>{row.at.replace("T", " ").slice(0, 16)}</td><td>{row.action}</td><td>{row.plan}</td><td>{row.reason}</td><td>{row.what_changed}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </>
  );
}
