/*
HistoryPage.tsx

WHAT IT DOES : Shows past decisions and the state of each strategy test.
WHY NEEDED   : You need to see what was decided, and what has really been proven.
CHANGE IT    : when you want to show more about past days or tests.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only), shows sample data.
*/
import { Badge, Card, indiaTime } from "../components/display";
import type { PastDecision, TestResult } from "../types/screenData";

const TEST_STATE = {
  not_run: { kind: "warn", text: "Not tested yet" },
  failed: { kind: "bad", text: "Failed the test" },
  passed: { kind: "good", text: "Passed the test (not approval to trade)" },
} as const;

export function HistoryPage({ decisions, tests }: { decisions: PastDecision[]; tests: TestResult[] }) {
  return (
    <>
      <h1>History</h1>
      <Card title="Strategy tests">
        {tests.map((test) => (
          <div key={`${test.strategy}-${test.version}`}>
            <h3>
              {test.strategy} ({test.version})
            </h3>
            <p>
              <Badge kind={TEST_STATE[test.state].kind}>{TEST_STATE[test.state].text}</Badge>
            </p>
            <p>{test.note}</p>
          </div>
        ))}
      </Card>
      <Card title="Past decisions">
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
