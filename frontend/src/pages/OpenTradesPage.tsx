/*
OpenTradesPage.tsx

WHAT IT DOES : Lists what is open now, real records only: the long-term PAPER positions with their gain or loss
               since bought. Intraday trades appear here once an intraday rule is approved and paper traded.
WHY NEEDED   : Owner (2 Dec 2026): no made-up trades; show the real paper positions from now on.
CHANGE IT    : when you want this screen to look different.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT. Reads data/long_term/paper/paper.json. Paper only: no real orders, not a suggestion.
*/
import { Badge, Card } from "../components/display";
import type { DashboardApi } from "../services/dashboardApi";
import type { LongTermPaper } from "../types/longTermData";
import { day, percent, price, rupees } from "./LongTermPage";
import { useAnswer } from "./TodayPage";

const tone = (x: number | null) => (x === null ? "" : x > 0 ? "up" : x < 0 ? "down" : "");

export function OpenTradesPage({ api, onLoggedOut }: { api: DashboardApi; onLoggedOut: () => void }) {
  const paper = useAnswer<LongTermPaper>(() => api.longTermPaper(), onLoggedOut);
  const p = paper?.kind === "ok" ? paper.data : null;
  return (
    <>
      <h1>Open trades</h1>
      <Card title="Long-term paper positions">
        <p>
          <Badge kind="warn">Paper only</Badge> <Badge kind="plain">No real orders</Badge>{" "}
          <Badge kind="plain">Not a suggestion</Badge>
        </p>
        {paper === null && <p className="note">Reading the paper record...</p>}
        {paper && paper.kind !== "ok" && <p>{paper.kind === "missing" ? paper.message : "The paper record could not be read."}</p>}
        {p?.status === "waiting" && (
          <p>
            <strong>Nothing open yet.</strong> {p.message}
          </p>
        )}
        {p?.status === "running" && (
          <>
            <p className="big-line">
              Paper money <strong>{rupees(p.value)}</strong> of {rupees(p.capital)}:{" "}
              <span className={tone(p.change)}>{percent(p.change)}</span> since {day(p.firstBuyDay)} (NIFTY 50{" "}
              <span className={tone(p.niftyChange)}>{percent(p.niftyChange)}</span>).
            </p>
            <div className="table-wrap">
              <table className="share-table">
                <thead>
                  <tr>
                    <th>Share</th>
                    <th>Bought on</th>
                    <th className="num">Buy price</th>
                    <th className="num">Last price</th>
                    <th className="num">Gain or loss</th>
                    <th>Sell from</th>
                  </tr>
                </thead>
                <tbody>
                  {[...p.open].sort((a, b) => b.change - a.change).map((o) => (
                    <tr key={o.slot}>
                      <td><strong>{o.share}</strong></td>
                      <td>{day(o.boughtOn)}</td>
                      <td className="num">{price(o.buyPrice)}</td>
                      <td className="num">{price(o.lastPrice)}<span className="sub">{day(o.lastDay)}</span></td>
                      <td className={`num strong ${tone(o.change)}`}>{percent(o.change)}</td>
                      <td>month-end of {o.sellFrom}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {p.empty.length > 0 && <p className="note">{p.empty.length} slot(s) empty, waiting for the next month-end.</p>}
          </>
        )}
      </Card>
      <Card title="Intraday trades">
        <p>None: no intraday rule has passed its test, so nothing is traded, on paper or for real.</p>
      </Card>
      <p className="note">
        You place and manage every real order at your broker. Your broker's app shows what you really hold.
      </p>
    </>
  );
}
