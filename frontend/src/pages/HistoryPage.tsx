/*
HistoryPage.tsx

WHAT IT DOES : Real records only: every intraday strategy test on past prices (clearly marked as tests, not money)
               and every long-term paper buy and sell from the paper record.
WHY NEEDED   : A failed test's result (for example -Rs 99,209) must never read as money lost (owner, 2 Dec 2026).
CHANGE IT    : when you want this screen to look different.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT. Reads the tool's status and data/long_term/paper/paper.json. No made-up data.
*/
import { Badge, Card, Field, indiaTime } from "../components/display";
import type { DashboardApi } from "../services/dashboardApi";
import type { LongTermPaper } from "../types/longTermData";
import type { SystemStatus, TestResult } from "../types/screenData";
import { day, percent, price } from "./LongTermPage";
import { useAnswer } from "./TodayPage";

const TEST_STATE = {
  not_run: { kind: "warn", text: "Not tested yet" },
  failed: { kind: "bad", text: "Failed its test: never used" },
  passed: { kind: "good", text: "Passed the first period (not approval to trade)" },
} as const;

const rupees = (value: number) =>
  `${value < 0 ? "-" : ""}Rs ${Math.abs(value).toLocaleString("en-IN", { maximumFractionDigits: 0 })}`;

function TestCard({ test }: { test: TestResult }) {
  return (
    <div className="test-version">
      <h3>
        Opening range breakout ({test.version}){test.current ? " - current rules" : " - old rules"}
      </h3>
      <p>
        <Badge kind={TEST_STATE[test.state].kind}>{TEST_STATE[test.state].text}</Badge>
      </p>
      {test.state === "not_run" && <p className="note">Waiting for its test on past prices. Until it passes, no suggestions.</p>}
      {test.state !== "not_run" && (
        <>
          <dl className="fields">
            <Field label="Test trades on past prices" value={test.trades ?? "NOT KNOWN"} />
            <Field label="Test result (imaginary money)" value={test.profit === null ? "NOT KNOWN" : <strong className={test.profit > 0 ? "up" : test.profit < 0 ? "down" : ""}>{rupees(test.profit)}</strong>} />
            <Field label="Test finished" value={test.finishedAt ? indiaTime(test.finishedAt) : "NOT KNOWN"} />
          </dl>
          <p className="note">
            This is a <strong>backtest</strong>: the rules replayed on 2022-2024 prices with imaginary money.{" "}
            <strong>No real money was lost.</strong>{" "}
            {test.state === "failed" && "The result was a loss after costs, so these rules were rejected and are never used."}
          </p>
        </>
      )}
    </div>
  );
}

function StrategyTests({ status }: { status: SystemStatus | null }) {
  if (!status) return <p>NOT KNOWN: the tool is not answering.</p>;
  const tests: TestResult[] | null | undefined = status.strategyTests;
  if (tests === undefined)
    return <p>NOT KNOWN: the running tool is an old version. Close its black window and start it again.</p>;
  if (tests === null) return <Badge kind="bad">NOT KNOWN: the test record cannot be read</Badge>;
  if (tests.length === 0) return <Badge kind="warn">Not tested yet</Badge>;
  const ordered = [...tests].reverse();
  const current = ordered.filter((t) => t.current);
  const old = ordered.filter((t) => !t.current);
  return (
    <>
      {current.map((t) => (
        <TestCard key={t.version} test={t} />
      ))}
      {old.length > 0 && (
        <details>
          <summary>Older rules tried ({old.length}), kept so a lucky version cannot hide the ones that failed</summary>
          {old.map((t) => (
            <TestCard key={t.version} test={t} />
          ))}
        </details>
      )}
    </>
  );
}

export function HistoryPage({ api, status, onLoggedOut }: { api: DashboardApi; status: SystemStatus | null; onLoggedOut: () => void }) {
  const paper = useAnswer<LongTermPaper>(() => api.longTermPaper(), onLoggedOut);
  const p = paper?.kind === "ok" ? paper.data : null;
  return (
    <>
      <h1>History</h1>
      <Card title="Long-term paper buys and sells">
        <p>
          <Badge kind="warn">Paper only</Badge> <Badge kind="plain">No real orders</Badge>
        </p>
        {paper === null && <p className="note">Reading the paper record...</p>}
        {paper && paper.kind !== "ok" && <p>{paper.kind === "missing" ? paper.message : "The paper record could not be read."}</p>}
        {p && p.history.length === 0 && <p>Nothing yet. {p.message}</p>}
        {p && p.history.length > 0 && (
          <div className="table-wrap">
            <table className="share-table">
              <thead>
                <tr>
                  <th>Day</th>
                  <th>Action</th>
                  <th>Share</th>
                  <th className="num">Price</th>
                  <th className="num">Trade result</th>
                  <th>Why</th>
                </tr>
              </thead>
              <tbody>
                {p.history.map((r, i) => (
                  <tr key={`${r.day}-${r.share}-${r.action}-${i}`}>
                    <td>{day(r.day)}</td>
                    <td>{r.action === "BUY" ? <Badge kind="plain">Paper buy</Badge> : <Badge kind="warn">Paper sell</Badge>}</td>
                    <td><strong>{r.share}</strong></td>
                    <td className="num">{price(r.price)}</td>
                    <td className={`num strong ${r.change === null ? "" : r.change > 0 ? "up" : "down"}`}>
                      {r.change === null ? "" : percent(r.change)}
                    </td>
                    <td>{r.why}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
      <Card title="Intraday strategy tests on past prices">
        <StrategyTests status={status} />
      </Card>
    </>
  );
}
