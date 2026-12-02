/*
HistoryPage.tsx

WHAT IT DOES : Shows past decisions and the real result of each strategy test version.
WHY NEEDED   : You need to see what was decided, and what has really been proven.
CHANGE IT    : when you want to show more about past days or tests.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8). Strategy tests are REAL, from Python's test record; past decisions are sample data.
*/
import { Badge, Card, Field, indiaTime } from "../components/display";
import type { PastDecision, SystemStatus, TestResult } from "../types/screenData";

const TEST_STATE = {
  not_run: { kind: "warn", text: "Not tested yet" },
  failed: { kind: "bad", text: "Failed the first period" },
  passed: { kind: "good", text: "Passed the first period (not approval to trade)" },
} as const;

const rupees = (value: number) =>
  `${value < 0 ? "-" : ""}Rs ${Math.abs(value).toLocaleString("en-IN", { maximumFractionDigits: 0 })}`;

function StrategyTests({ status }: { status: SystemStatus | null }) {
  if (!status) return <p>NOT KNOWN: the tool is not answering.</p>;
  const tests: TestResult[] | null | undefined = status.strategyTests;
  if (tests === undefined)
    return <p>NOT KNOWN: the running tool is an old version. Close its black window and start it again.</p>;
  if (tests === null) return <Badge kind="bad">NOT KNOWN: the test record cannot be read</Badge>;
  if (tests.length === 0) return <Badge kind="warn">Not tested yet</Badge>;
  return (
    <>
      {[...tests].reverse().map((test) => (
        <div key={test.version} className="test-version">
          <h3>
            Opening range breakout ({test.version}){test.current ? " - current rules" : ""}
          </h3>
          <p>
            <Badge kind={TEST_STATE[test.state].kind}>{TEST_STATE[test.state].text}</Badge>
          </p>
          {test.state !== "not_run" && (
            <dl className="fields">
              <Field label="Trades" value={test.trades ?? "NOT KNOWN"} />
              <Field label="Result after costs" value={test.profit === null ? "NOT KNOWN" : rupees(test.profit)} />
              <Field label="Finished" value={test.finishedAt ? indiaTime(test.finishedAt) : "NOT KNOWN"} />
            </dl>
          )}
        </div>
      ))}
      <p className="note">Every version tried is kept, so a lucky version cannot hide the ones that failed.</p>
    </>
  );
}

export function HistoryPage({ decisions, status }: { decisions: PastDecision[]; status: SystemStatus | null }) {
  return (
    <>
      <h1>History</h1>
      <Card title="Strategy tests (real)">
        <StrategyTests status={status} />
      </Card>
      <Card title="Past decisions (sample)">
        {decisions.length === 0 && <p>Nothing recorded.</p>}
        <ul className="history">
          {decisions.map((item) => (
            <li key={`${item.at}-${item.summary}`}>
              <span>{indiaTime(item.at)}</span>
              <Badge kind="plain">{item.result === "suggested" ? "Suggested" : "No trade"}</Badge>
              <span>{item.summary}</span>
            </li>
          ))}
        </ul>
      </Card>
    </>
  );
}
