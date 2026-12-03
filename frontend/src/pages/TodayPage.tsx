/*
TodayPage.tsx

WHAT IT DOES : The first screen, real data only: the Stop switch, IPOs open to apply today (highlighted), the
               long-term paper trading money, and whether the intraday strategy may make suggestions yet.
WHY NEEDED   : Owner (2 Dec 2026): no made-up figures; show what is happening now and highlight what needs a look.
CHANGE IT    : when you want the first screen to show something else.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT. Reads the tool's status, data/ipo/ratings.json and data/long_term/paper/paper.json.
               No suggestion, no order. Intraday suggestions stay off until a rule passes its test.
*/
import { useEffect, useState } from "react";
import { Badge, Card } from "../components/display";
import { indiaToday, liveStatus, OpenNowIpos } from "../components/IpoOpenNow";
import { StatTile } from "../components/StatTile";
import type { DashboardApi } from "../services/dashboardApi";
import type { IpoList } from "../types/ipoData";
import type { LongTermAnswer, LongTermPaper } from "../types/longTermData";
import type { SystemStatus } from "../types/screenData";
import { day, percent, rupees } from "./LongTermPage";

export function useAnswer<T>(load: () => Promise<LongTermAnswer<T>>, onLoggedOut: () => void) {
  const [answer, setAnswer] = useState<LongTermAnswer<T> | null>(null);
  useEffect(() => {
    let live = true;
    void load().then((a) => {
      if (!live) return;
      if (a.kind === "logged_out") onLoggedOut();
      setAnswer(a);
    });
    return () => {
      live = false;
    };
    // load and onLoggedOut are new functions each time; read once per screen
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  return answer;
}

function intradayState(status: SystemStatus | null): { text: string; tone: "good" | "warn" | "bad" } {
  const tests = status?.strategyTests;
  if (!tests) return { text: "Not known", tone: "bad" };
  const current = tests.find((t) => t.current);
  if (current?.state === "passed") return { text: "Test passed", tone: "good" };
  return { text: "Off", tone: "warn" };
}

export function TodayPage({ api, status, onLoggedOut }: { api: DashboardApi; status: SystemStatus | null; onLoggedOut: () => void }) {
  const ipos = useAnswer<IpoList>(() => api.ipoList(), onLoggedOut);
  const paper = useAnswer<LongTermPaper>(() => api.longTermPaper(), onLoggedOut);
  const today = indiaToday();
  const stopOn = status ? status.stopOn : null;
  const openCount = ipos?.kind === "ok" ? ipos.data.ipos.filter((i) => liveStatus(i, today) === "open").length : null;
  const p = paper?.kind === "ok" ? paper.data : null;
  const intraday = intradayState(status);

  return (
    <>
      <div className="tiles">
        <StatTile label="Stop switch" value={stopOn === false ? "Off" : stopOn ? "On" : "Not known"}
          tone={stopOn === false ? "good" : "bad"} href="#safety" />
        <StatTile label="IPOs open to apply" value={openCount === null ? "..." : openCount}
          tone={openCount ? "warn" : undefined} href="#ipo" />
        <StatTile label="Long-term paper" href="#longterm"
          value={p?.status === "running" ? percent(p.change) : p ? "Waiting" : "Not run"}
          tone={p?.status === "running" && p.change !== null ? (p.change >= 0 ? "good" : "bad") : undefined} />
        <StatTile label="Intraday suggestions" value={intraday.text} tone={intraday.tone} href="#history" />
      </div>

      <h1>Today</h1>

      <Card title="Open to apply now: IPOs">
        {ipos === null && <p className="note">Reading the saved IPO ratings...</p>}
        {ipos?.kind === "ok" && <OpenNowIpos ipos={ipos.data.ipos} today={today} />}
        {ipos && ipos.kind !== "ok" && <p className="note">{ipos.kind === "missing" ? ipos.message : "The IPO list could not be read."}</p>}
        <p className="note">
          Click an IPO to open its score and reasons. The decision is the scorecard's (Good or better is APPLY); an IPO
          not scored yet stays AVOID until scored. The tool never applies for you. <a href="#ipo">See every IPO and its reasons</a>.
        </p>
      </Card>

      <Card title="Long-term paper trading">
        {paper === null && <p className="note">Reading the paper record...</p>}
        {paper && paper.kind !== "ok" && <p>{paper.kind === "missing" ? paper.message : "The paper record could not be read."}</p>}
        {p && (
          <>
            <p>
              <Badge kind="warn">Paper only</Badge> <Badge kind="plain">No real orders</Badge>
            </p>
            {p.status === "waiting" ? (
              <p>{p.message}</p>
            ) : (
              <p className="big-line">
                Paper money <strong>{rupees(p.value)}</strong> ({percent(p.change)} since {day(p.firstBuyDay)}), NIFTY 50{" "}
                {percent(p.niftyChange)} on the same days. {p.open.length} paper positions open.
              </p>
            )}
            <p className="note">
              Prices up to {day(p.newestPrices)}. <a href="#longterm">Open the paper trading panel</a>.
            </p>
          </>
        )}
      </Card>

      <Card title="Intraday suggestions">
        <p>
          <Badge kind={intraday.tone}>{intraday.text}</Badge>{" "}
          {intraday.tone === "good"
            ? "The current rules passed their first test. Suggestions still need your approval to switch on."
            : "No intraday suggestions are made: the current rules have not passed their test on past prices yet."}
        </p>
        <p className="note">
          Test results are on <a href="#history">History</a>. Keeping cash is a valid decision.
        </p>
      </Card>
    </>
  );
}
