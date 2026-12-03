/*
LongTermPage.tsx

WHAT IT DOES : The Long term section: a list of shares you can search, filter and sort by a measured fact, and a
               page per share with its returns beside NIFTY, year by year, dividends, largest fall, data warnings,
               and the deciding factors (technical, fundamental, management calls, news) each with its reason.
               Also the long-term PAPER trading panel (long_term/paper_long_term.py): paper money, open paper
               positions, every paper buy and sell, the plan for the next month-end, and a button that runs paper
               trading now (it also runs by itself every weekday evening). Paper only: no real orders.
WHY NEEDED   : Long-term holding needs facts measured the same way for every share, with gaps shown honestly.
CHANGE IT    : when you want this screen to look different. How figures are worked out: docs/LONG_TERM_PLAN.md.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (information only). Reads facts saved by long_term/build_long_term_facts.py. No score, rank
               or suggestion: nothing here says buy, sell or hold (docs/LONG_TERM_FACTORS_PLAN.md section 6).
*/
import { useEffect, useMemo, useState } from "react";
import { Badge, Card, Field, Reasons } from "../components/display";
import { GrowthChart } from "../components/GrowthChart";
import type { DashboardApi } from "../services/dashboardApi";
import { MARKET_SECTIONS } from "../services/marketSections";
import type {
  Factor,
  FactorReadout,
  FactorSide,
  LongTermAnswer,
  LongTermCompany,
  LongTermList,
  LongTermPaper,
  LongTermRow,
  PaperPlan,
  PaperRunState,
} from "../types/longTermData";

const NOT_KNOWN = "not known";
const PAGE_ROWS = 50;

export function percent(x: number | null | undefined, sign = true): string {
  if (x === null || x === undefined || !Number.isFinite(x)) return NOT_KNOWN;
  const text = `${(x * 100).toFixed(1)}%`;
  return sign && x > 0 ? `+${text}` : text;
}

export function rupees(x: number | null | undefined): string {
  if (x === null || x === undefined || !Number.isFinite(x)) return NOT_KNOWN;
  if (x >= 1e7) return `Rs ${(x / 1e7).toFixed(x >= 1e9 ? 0 : 1)} crore`;
  if (x >= 1e5) return `Rs ${(x / 1e5).toFixed(1)} lakh`;
  return `Rs ${Math.round(x).toLocaleString("en-IN")}`;
}

export function price(x: number | null | undefined): string {
  if (x === null || x === undefined || !Number.isFinite(x)) return NOT_KNOWN;
  return `Rs ${x.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
}

export function day(iso: string | null | undefined): string {
  if (!iso) return NOT_KNOWN;
  const when = new Date(`${iso.slice(0, 10)}T00:00:00Z`);
  if (Number.isNaN(when.getTime())) return NOT_KNOWN;
  return when.toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
}

const tone = (x: number | null) => (x === null ? "unknown" : x > 0 ? "up" : x < 0 ? "down" : "");

const SORTS = {
  value: { label: "Traded a day", get: (r: LongTermRow) => r.medianValue },
  change1: { label: "Last 1 year", get: (r: LongTermRow) => r.change1 },
  perYear3: { label: "3 years, per year", get: (r: LongTermRow) => r.perYear3 },
  perYear5: { label: "5 years, per year", get: (r: LongTermRow) => r.perYear5 },
  perYear10: { label: "10 years, per year", get: (r: LongTermRow) => r.perYear10 },
  fall: { label: "Smallest largest fall", get: (r: LongTermRow) => r.largestFall },
  swing: { label: "Smallest price swing", get: (r: LongTermRow) => (r.priceSwing === null ? null : -r.priceSwing) },
  symbol: { label: "Symbol A to Z", get: () => 0 },
} as const;
type SortName = keyof typeof SORTS;

const SMALLEST_VALUE = { any: 0, lakh10: 1e6, crore1: 1e7, crore10: 1e8 } as const;
type ValueFloor = keyof typeof SMALLEST_VALUE;

export function LongTermPage({ api, onLoggedOut }: { api: DashboardApi; onLoggedOut: () => void }) {
  const section = MARKET_SECTIONS.longterm;
  const [list, setList] = useState<LongTermAnswer<LongTermList> | null>(null);
  const [picked, setPicked] = useState<string | null>(null);

  useEffect(() => {
    let live = true;
    void api.longTermList().then((answer) => {
      if (!live) return;
      if (answer.kind === "logged_out") onLoggedOut();
      setList(answer);
    });
    return () => {
      live = false;
    };
    // onLoggedOut is a new function each time; the list must not be fetched again for that
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [api]);

  return (
    <>
      <h1>{section.title}</h1>
      <p className="note">{section.covers}</p>
      <Card>
        <p>
          <Badge kind="warn">{section.state}</Badge> <Badge kind="plain">No suggestions</Badge>
        </p>
        <p className="note">
          Facts measured from saved NSE files, worked out the same way for every share. Nothing here says buy, sell or
          hold. Past returns do not say what comes next.
          {list?.kind === "ok" &&
            ` Prices up to ${day(list.data.lastDay)}; splits, bonuses and dividends recorded for ${list.data.actionsCover ?? NOT_KNOWN}.`}
        </p>
      </Card>
      {!picked && <PaperPanel api={api} onLoggedOut={onLoggedOut} />}
      {list === null && <p className="note">Reading the saved facts...</p>}
      {list?.kind === "no_answer" && (
        <p role="alert" className="reply not-done">
          The tool did not answer, so no facts can be shown. Check that its black window is open.
        </p>
      )}
      {list?.kind === "missing" && (
        <Card title="Facts not built yet">
          <p>{list.message}</p>
          <p className="note">It reads the saved files only (no internet) and takes a few minutes.</p>
        </Card>
      )}
      {list?.kind === "ok" &&
        (picked ? (
          <CompanyView api={api} symbol={picked} onBack={() => setPicked(null)} onLoggedOut={onLoggedOut} />
        ) : (
          <ShareList data={list.data} onPick={setPicked} />
        ))}
      <Card title="Not known yet">
        <Reasons items={[...section.stillNeeded]} />
      </Card>
    </>
  );
}

const HISTORY_ROWS = 20;

const RUN_WORDS = { never: "Not run yet", running: "Running", done: "Last run done", failed: "Last run stopped" } as const;
const RUN_TONE = { never: "plain", running: "warn", done: "good", failed: "bad" } as const;

function when(iso: string | undefined): string {
  if (!iso) return "";
  const at = new Date(iso);
  return Number.isNaN(at.getTime())
    ? ""
    : at.toLocaleString("en-IN", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", timeZone: "Asia/Kolkata" });
}

/** The automatic run: its state, and a button that starts one now. */
function PaperRun({ run, onRun, reply }: { run: PaperRunState | null; onRun: () => void; reply: string }) {
  const word = run?.state ?? "never";
  return (
    <div className="paper-run">
      <p>
        <Badge kind={RUN_TONE[word]}>{RUN_WORDS[word]}</Badge>{" "}
        {run?.at && <span className="soft-text">{when(run.at)}</span>} {run?.message}
      </p>
      <p className="note">
        Runs by itself when the dashboard starts and every weekday after 19:15: NSE&apos;s daily files first, then the
        paper buys and sells.
      </p>
      <div className="buttons">
        <button type="button" onClick={onRun} disabled={word === "running"}>
          {word === "running" ? "Running..." : "Run paper trading now"}
        </button>
        {reply && <span className="soft-text">{reply}</span>}
      </div>
    </div>
  );
}

/** What the paper system will do at the next month-end. Shown only; booked on the month-end close. */
function PaperPlanView({ plan }: { plan: PaperPlan }) {
  const month = new Date(`${plan.decisionMonthEnd}T00:00:00Z`).toLocaleDateString("en-IN", {
    month: "long",
    year: "numeric",
    timeZone: "UTC",
  });
  return (
    <>
      <h3>Plan for the next month-end: last trading day of {month}</h3>
      {plan.stopped && (
        <p role="alert" className="reply not-done">
          The Stop switch is on ({plan.stopped}): no new paper buy will be made. Held shares are still sold on time.
        </p>
      )}
      <p>
        <strong>Due to be sold:</strong>{" "}
        {plan.dueToSell.length ? plan.dueToSell.map((d) => `${d.share} (bought ${day(d.boughtOn)})`).join(", ") : "none"}
        {". "}
        <strong>Slots to fill:</strong> {plan.slotsToFill}
      </p>
      {plan.wouldBuy.length > 0 && (
        <div className="table-wrap">
          <table className="share-table">
            <caption className="note">Would buy if the month ended on {day(plan.pricesFrom)}</caption>
            <thead>
              <tr>
                <th>Share</th>
                <th className="num">Price</th>
                <th className="num">Slot money</th>
                <th className="num">Whole shares</th>
              </tr>
            </thead>
            <tbody>
              {plan.wouldBuy.map((w) => (
                <tr key={w.share}>
                  <td>{w.share}</td>
                  <td className="num">{price(w.price)}</td>
                  <td className="num">{rupees(w.money)}</td>
                  <td className="num">{w.shares}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <p className="note">{plan.note}</p>
    </>
  );
}

export function PaperPanel({ api, onLoggedOut }: { api: DashboardApi; onLoggedOut: () => void }) {
  const [answer, setAnswer] = useState<LongTermAnswer<LongTermPaper> | null>(null);
  const [run, setRun] = useState<PaperRunState | null>(null);
  const [reply, setReply] = useState("");
  const [allHistory, setAllHistory] = useState(false);
  const [round, setRound] = useState(0);

  useEffect(() => {
    let live = true;
    void api.longTermPaper().then((a) => {
      if (!live) return;
      if (a.kind === "logged_out") onLoggedOut();
      setAnswer(a);
    });
    void api.paperRunState().then((a) => {
      if (live && a.kind === "ok") setRun(a.data);
    });
    return () => {
      live = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [api, round]);

  // while a run is going, look again every 5 seconds; otherwise every 5 minutes (the evening run)
  useEffect(() => {
    const timer = window.setTimeout(() => setRound((r) => r + 1), run?.state === "running" ? 5000 : 300000);
    return () => window.clearTimeout(timer);
  }, [run, round]);

  async function startRun() {
    setReply("Starting...");
    const result = await api.paperRun();
    setReply(result.message);
    setRound((r) => r + 1);
  }

  const badges = (
    <p>
      <Badge kind="warn">Paper only</Badge> <Badge kind="plain">No real orders</Badge>{" "}
      <Badge kind="plain">Not a suggestion</Badge>
    </p>
  );
  const runner = <PaperRun run={run} onRun={() => void startRun()} reply={reply} />;
  if (answer === null) return <Card title="Paper trading">{badges}<p className="note">Reading the paper record...</p></Card>;
  if (answer.kind !== "ok")
    return (
      <Card title="Paper trading">
        {badges}
        {runner}
        <p>{answer.kind === "missing" ? answer.message : "The paper record could not be read."}</p>
      </Card>
    );
  const p = answer.data;
  const history = allHistory ? p.history : p.history.slice(0, HISTORY_ROWS);
  return (
    <Card title="Paper trading">
      {badges}
      {runner}
      <p className="note">
        Rule: {p.rule}. Paper money {rupees(p.capital)}, costs included, dividends not counted. Prices up to{" "}
        {day(p.newestPrices)}.
      </p>
      {p.status === "waiting" ? (
        <p>
          <Badge kind="plain">Waiting</Badge> {p.message}
        </p>
      ) : (
        <>
          <dl className="fields">
            <Field label="Paper money now" value={rupees(p.value)} />
            <Field label={`Change since ${day(p.firstBuyDay)}`} value={<span className={tone(p.change)}>{percent(p.change)}</span>} />
            <Field label="NIFTY 50, same days" value={<span className={tone(p.niftyChange)}>{percent(p.niftyChange)}</span>} />
            <Field label="Closed trades, won" value={p.closed ? `${p.won} of ${p.closed}` : "none closed yet"} />
          </dl>
          <p className="note">{p.message}</p>
          <h3>Open paper positions ({p.open.length})</h3>
          <div className="table-wrap">
            <table className="share-table">
              <thead>
                <tr>
                  <th>Slot</th>
                  <th>Share</th>
                  <th>Bought on</th>
                  <th className="num">Shares</th>
                  <th className="num">Buy price</th>
                  <th className="num">Last price</th>
                  <th className="num">Change</th>
                  <th>Sell from</th>
                </tr>
              </thead>
              <tbody>
                {p.open.map((o) => (
                  <tr key={o.slot}>
                    <td>{o.slot}</td>
                    <td>{o.share}</td>
                    <td>{day(o.boughtOn)}</td>
                    <td className="num">{o.shares ?? NOT_KNOWN}</td>
                    <td className="num">{price(o.buyPrice)}</td>
                    <td className="num">
                      {price(o.lastPrice)}
                      <span className="sub">{day(o.lastDay)}</span>
                    </td>
                    <td className={`num ${tone(o.change)}`}>{percent(o.change)}</td>
                    <td>month-end of {o.sellFrom}</td>
                  </tr>
                ))}
                {p.empty.map((e) => (
                  <tr key={`e${e.slot}`}>
                    <td>{e.slot}</td>
                    <td colSpan={7}>Empty, {rupees(e.money)} waiting for the next month-end</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {p.plan && <PaperPlanView plan={p.plan} />}
          <h3>Paper buys and sells, newest first ({p.history.length})</h3>
          <div className="table-wrap">
            <table className="share-table">
              <thead>
                <tr>
                  <th>Day</th>
                  <th>Action</th>
                  <th>Share</th>
                  <th className="num">Price</th>
                  <th className="num">Trade change</th>
                  <th>Why</th>
                </tr>
              </thead>
              <tbody>
                {history.map((r, i) => (
                  <tr key={`${r.day}-${r.share}-${r.action}-${i}`}>
                    <td>{day(r.day)}</td>
                    <td>{r.action === "BUY" ? "Paper buy" : "Paper sell"}</td>
                    <td>{r.share}</td>
                    <td className="num">{price(r.price)}</td>
                    <td className={`num ${tone(r.change)}`}>{r.change === null ? "" : percent(r.change)}</td>
                    <td>{r.why}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {p.history.length > HISTORY_ROWS && (
            <div className="buttons">
              <button type="button" onClick={() => setAllHistory(!allHistory)}>
                {allHistory ? "Show the newest only" : `Show all ${p.history.length}`}
              </button>
            </div>
          )}
        </>
      )}
    </Card>
  );
}

function ShareList({ data, onPick }: { data: LongTermList; onPick: (symbol: string) => void }) {
  const [search, setSearch] = useState("");
  const [sort, setSort] = useState<SortName>("value");
  const [floor, setFloor] = useState<ValueFloor>("crore1");
  const [tradingOnly, setTradingOnly] = useState(true);
  const [shown, setShown] = useState(PAGE_ROWS);

  const rows = useMemo(() => {
    const words = search.trim().toUpperCase();
    const chosen = data.companies.filter(
      (r) =>
        (!tradingOnly || r.stillTrading) &&
        (words !== "" || (r.medianValue ?? 0) >= SMALLEST_VALUE[floor]) &&
        (words === "" || r.symbol.includes(words) || (r.name ?? "").toUpperCase().includes(words)),
    );
    const get = SORTS[sort].get;
    return chosen.sort((a, b) => {
      if (sort === "symbol") return a.symbol.localeCompare(b.symbol);
      const x = get(a);
      const y = get(b);
      if (x === null || y === null) return x === null ? (y === null ? a.symbol.localeCompare(b.symbol) : 1) : -1;
      return y - x || a.symbol.localeCompare(b.symbol);
    });
  }, [data, search, sort, floor, tradingOnly]);

  return (
    <Card title={`Shares (${rows.length.toLocaleString("en-IN")} of ${data.companies.length.toLocaleString("en-IN")})`}>
      <div className="filter-row">
        <label>
          Find a share
          <input
            type="search"
            value={search}
            placeholder="Symbol or company name"
            onChange={(e) => {
              setSearch(e.target.value);
              setShown(PAGE_ROWS);
            }}
          />
        </label>
        <label>
          Sort by (a past fact, not a ranking)
          <select value={sort} onChange={(e) => setSort(e.target.value as SortName)}>
            {Object.entries(SORTS).map(([key, s]) => (
              <option key={key} value={key}>
                {s.label}
              </option>
            ))}
          </select>
        </label>
        <label>
          Traded a day, at least
          <select value={floor} onChange={(e) => setFloor(e.target.value as ValueFloor)} disabled={search !== ""}>
            <option value="any">Any amount</option>
            <option value="lakh10">Rs 10 lakh</option>
            <option value="crore1">Rs 1 crore</option>
            <option value="crore10">Rs 10 crore</option>
          </select>
        </label>
        <label className="inline">
          <input type="checkbox" checked={tradingOnly} onChange={(e) => setTradingOnly(e.target.checked)} />
          Trading on {day(data.lastDay)} only
        </label>
      </div>
      <p className="note">
        Returns are price only, from the adjusted close. "Per year" is the steady yearly rate that gives the same total.
        A share whose figure crosses a price break we cannot explain shows {NOT_KNOWN}.
      </p>
      <div className="table-wrap">
        <table className="share-table">
          <thead>
            <tr>
              <th>Share</th>
              <th className="num">Last close</th>
              <th className="num">1 year</th>
              <th className="num">3 yrs /yr</th>
              <th className="num">5 yrs /yr</th>
              <th className="num">10 yrs /yr</th>
              <th className="num">Largest fall</th>
              <th className="num">Traded a day</th>
              <th>Checks</th>
            </tr>
          </thead>
          <tbody>
            {rows.slice(0, shown).map((r) => (
              <tr key={r.symbol}>
                <td>
                  <button type="button" className="link-button" onClick={() => onPick(r.symbol)}>
                    {r.symbol}
                  </button>
                  <span className="sub">{r.name ?? "name not in the saved list"}</span>
                </td>
                <td className="num">{price(r.lastClose)}</td>
                {[r.change1, r.perYear3, r.perYear5, r.perYear10].map((x, i) => (
                  <td key={i} className={`num ${tone(x)}`}>
                    {percent(x)}
                  </td>
                ))}
                <td className="num">{percent(r.largestFall)}</td>
                <td className="num">{rupees(r.medianValue)}</td>
                <td>
                  {!r.stillTrading && <Badge kind="bad">Last traded {day(r.lastDay)}</Badge>}
                  {r.untrustedBreaks > 0 && <Badge kind="warn">Price break</Badge>}
                  {r.daysOutsideEq > 0 && <Badge kind="warn">Restricted days</Badge>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {rows.length === 0 && <p className="note">No share matches.</p>}
      {rows.length > shown && (
        <div className="buttons">
          <button type="button" onClick={() => setShown(shown + PAGE_ROWS)}>
            Show {Math.min(PAGE_ROWS, rows.length - shown)} more
          </button>
        </div>
      )}
    </Card>
  );
}

function CompanyView(props: { api: DashboardApi; symbol: string; onBack: () => void; onLoggedOut: () => void }) {
  const { api, symbol, onBack, onLoggedOut } = props;
  const [answer, setAnswer] = useState<LongTermAnswer<LongTermCompany> | null>(null);

  useEffect(() => {
    let live = true;
    void api.longTermCompany(symbol).then((a) => {
      if (!live) return;
      if (a.kind === "logged_out") onLoggedOut();
      setAnswer(a);
    });
    return () => {
      live = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [api, symbol]);

  const back = (
    <div className="buttons">
      <button type="button" onClick={onBack}>
        Back to the list
      </button>
    </div>
  );
  if (answer === null) return <p className="note">Reading {symbol}...</p>;
  if (answer.kind !== "ok")
    return (
      <>
        {back}
        <p role="alert" className="reply not-done">
          {answer.kind === "missing" ? answer.message : `The facts for ${symbol} could not be read.`}
        </p>
      </>
    );
  return (
    <>
      {back}
      <Company c={answer.data} />
    </>
  );
}

export function Company({ c }: { c: LongTermCompany }) {
  const untrusted = c.breaks.filter((b) => b.untrusted);
  const other = c.breaks.filter((b) => !b.untrusted);
  const warnings: string[] = [];
  if (!c.stillTrading) warnings.push(`Not traded on the latest saved day. Last traded ${day(c.lastDay)}.`);
  if (c.trustedFrom !== c.firstDay)
    warnings.push(
      `Prices before ${day(c.trustedFrom)} cannot be compared with later ones, so figures across that day are not known and the chart, largest fall and year range start there. Break(s): ${untrusted
        .map((b) => `${day(b.day)} (${b.kind})`)
        .join("; ")}.`,
    );
  if (untrusted.some((b) => b.day > "2024-12-31"))
    warnings.push("A break after 2024 may be a split or bonus: NSE's 2025-2026 company-action record is not saved yet.");
  if (c.trading.daysOutsideEq > 0)
    warnings.push(
      `Traded outside the normal EQ series on ${c.trading.daysOutsideEq} of the last ${c.trading.marketDays} market days (BE, BZ or similar: restricted or warned by the exchange).`,
    );
  if (c.trading.daysTraded < c.trading.marketDays * 0.9)
    warnings.push(`Traded on only ${c.trading.daysTraded} of the last ${c.trading.marketDays} market days.`);
  const fall = c.largestFall;
  const paidYears = c.years.filter((y) => y.year <= 2024);

  return (
    <>
      <Card>
        <div className="card-head">
          <h3>{c.name ?? c.symbol}</h3>
          <Badge kind="plain">{c.symbol}</Badge>
          {c.stillTrading ? <Badge kind="good">Trading</Badge> : <Badge kind="bad">Not trading</Badge>}
        </div>
        <dl className="fields">
          <Field label="Last close" value={`${price(c.lastClose)} (${day(c.lastDay)})`} />
          <Field label="52-week range" value={`${price(c.yearRange.low)} - ${price(c.yearRange.high)}`} />
          <Field label="Largest fall" value={percent(fall.fall)} />
          <Field label="Price swing a year" value={percent(c.priceSwing, false)} />
          <Field label="Traded a day" value={rupees(c.trading.medianValue)} />
          <Field label="Saved prices" value={`${day(c.firstDay)} - ${day(c.lastDay)}`} />
        </dl>
        <p className="note">
          ISIN {c.isin ?? NOT_KNOWN} · Listed {day(c.listed)} · Face value{" "}
          {c.faceValue ? `Rs ${c.faceValue}` : NOT_KNOWN}
          {c.otherSymbols.length > 0 && ` · Also traded as ${c.otherSymbols.join(", ")}`}. 52-week range is adjusted for
          recorded splits.
        </p>
      </Card>
      {warnings.length > 0 && (
        <div className="warnings" role="note">
          <strong>Read before using these figures</strong>
          <Reasons items={warnings} />
        </div>
      )}
      {c.factors ? (
        <FactorCard readout={c.factors} />
      ) : (
        <Card title="Deciding factors">
          <p className="note">Not built yet for this share. Run Build Long Term Facts again.</p>
        </Card>
      )}
      <Card title="Growth of 100, beside NIFTY 50">
        <GrowthChart points={c.chart} shareName={c.symbol} />
      </Card>
      <Card title="Returns">
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Period</th>
                <th>From</th>
                <th className="num">Share, total</th>
                <th className="num">Share, per year</th>
                <th className="num">NIFTY, total</th>
                <th className="num">NIFTY, per year</th>
              </tr>
            </thead>
            <tbody>
              {c.windows.map((w) => (
                <tr key={w.years}>
                  <td>{w.years === 1 ? "1 year" : `${w.years} years`}</td>
                  <td>{day(w.from)}</td>
                  <td className={`num ${tone(w.change)}`}>{percent(w.change)}</td>
                  <td className={`num ${tone(w.perYear)}`}>{w.years === 1 ? "-" : percent(w.perYear)}</td>
                  <td className="num">{percent(w.niftyChange)}</td>
                  <td className="num">{w.years === 1 ? "-" : percent(w.niftyPerYear)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <Reasons
          items={c.windows
            .filter((w) => w.notKnownBecause)
            .map((w) => `${w.years} year${w.years > 1 ? "s" : ""}: ${NOT_KNOWN}, ${w.notKnownBecause}.`)}
        />
        <p className="note">
          Largest fall: {percent(fall.fall)} from the high of {day(fall.highDay)} to {day(fall.lowDay)}
          {fall.fall !== null && fall.fall < 0
            ? fall.backToHighDay
              ? `; back to that high on ${day(fall.backToHighDay)}.`
              : "; not back to that high yet."
            : "."}{" "}
          Measured since {day(fall.since)}.
        </p>
      </Card>
      <Card title="Year by year">
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Year</th>
                <th className="num">Share price</th>
                <th className="num">NIFTY</th>
                <th className="num">Dividends a share</th>
                <th className="num">Dividend yield</th>
              </tr>
            </thead>
            <tbody>
              {[...c.years].reverse().map((y) => (
                <tr key={y.year}>
                  <td>
                    {y.year}
                    {y.partYear && <span className="sub">part year, {`${day(y.from)} - ${day(y.to)}`}</span>}
                  </td>
                  <td className={`num ${tone(y.change)}`}>{percent(y.change)}</td>
                  <td className="num">{percent(y.niftyChange)}</td>
                  <td className="num">{y.year > 2024 ? NOT_KNOWN : y.dividendRupees ? `Rs ${y.dividendRupees}` : "none"}</td>
                  <td className="num">{y.year > 2024 ? NOT_KNOWN : percent(y.dividendYield, false)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="note">
          Dividends are from NSE's record, 2016-2024 ({paidYears.length} years). A yield is the dividend divided by the
          price the day before it was paid out. Dividends a share are as paid at the time, before any later split.
        </p>
      </Card>
      {(c.dividends.length > 0 || c.splitsAndBonuses.length > 0 || c.breaks.length > 0) && (
        <Card title="Record">
          {c.splitsAndBonuses.length > 0 && (
            <details>
              <summary>Splits and bonuses applied ({c.splitsAndBonuses.length})</summary>
              <Reasons items={c.splitsAndBonuses.map((a) => `${day(a.day)}: ${a.text}`)} />
            </details>
          )}
          {c.dividends.length > 0 && (
            <details>
              <summary>Dividends ({c.dividends.length})</summary>
              <Reasons
                items={c.dividends.map((d) => `${day(d.day)}: Rs ${d.rupees} a share, yield ${percent(d.yield, false)}`)}
              />
            </details>
          )}
          {c.breaks.length > 0 && (
            <details open={untrusted.length > 0}>
              <summary>
                Large overnight moves ({untrusted.length} untrusted, {other.length} other)
              </summary>
              <Reasons
                items={c.breaks.map(
                  (b) =>
                    `${day(b.day)}: opened at ${percent(b.ratio - 1)} from the day before; ${b.kind}${b.untrusted ? " (figures across it not known)" : ""}`,
                )}
              />
            </details>
          )}
        </Card>
      )}
    </>
  );
}

const SIDE_BADGE: Record<FactorSide, "good" | "bad" | "plain" | "warn"> = {
  supports: "good",
  against: "bad",
  neutral: "plain",
  "not known": "warn",
};

function FactorRow({ f }: { f: Factor }) {
  const quotes = f.quotes ? [...f.quotes.positive, ...f.quotes.caution] : [];
  return (
    <tr>
      <td>{f.name}</td>
      <td className="num">{f.shown ?? NOT_KNOWN}</td>
      <td>
        <Badge kind={SIDE_BADGE[f.side]}>{f.side}</Badge>
      </td>
      <td>
        {f.why}
        {f.source && <span className="sub">{f.source}</span>}
        {quotes.length > 0 && (
          <details>
            <summary>What was said ({quotes.length})</summary>
            <Reasons
              items={quotes.map(
                (q) =>
                  `${q.day ? `${day(q.day)}: ` : ""}"${q.text}"${q.phrases && q.phrases.length > 0 ? ` [${q.phrases.join(", ")}]` : ""}`,
              )}
            />
          </details>
        )}
      </td>
    </tr>
  );
}

export function FactorCard({ readout }: { readout: FactorReadout }) {
  return (
    <Card title={`Deciding factors, as of ${day(readout.asOf)}`}>
      <div className="warnings" role="note">
        <strong>No verdict</strong>
        <p>{readout.verdictNote}</p>
      </div>
      {readout.groups.map((g) => {
        const known = g.factors.length - g.counts["not known"];
        return (
          <section key={g.key} className="factor-group" aria-label={g.name}>
            <h4>
              {g.name}{" "}
              <span className="sub">
                {known === 0
                  ? "not known yet"
                  : `${g.counts.supports} support, ${g.counts.against} against, ${g.counts.neutral} neutral, ${g.counts["not known"]} not known`}
              </span>
            </h4>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Factor</th>
                    <th className="num">Figure</th>
                    <th>Side</th>
                    <th>Why</th>
                  </tr>
                </thead>
                <tbody>
                  {g.factors.map((f) => (
                    <FactorRow key={f.key} f={f} />
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        );
      })}
      <p className="note">
        Each factor's limits are fixed in docs/LONG_TERM_FACTORS_PLAN.md. "Supports" and "against" say which side of a
        fixed limit a figure falls on; they are not advice. Results, shareholding and call transcripts are read only
        from files saved on this PC.
      </p>
    </Card>
  );
}
