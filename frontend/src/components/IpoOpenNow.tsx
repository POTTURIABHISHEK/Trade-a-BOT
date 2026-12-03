/*
IpoOpenNow.tsx

WHAT IT DOES : Works out from the bidding dates which IPOs can be applied for today (India date), how many days are
               left and the smallest amount one lot needs, and shows them as highlighted cards.
WHY NEEDED   : Owner (2 Dec 2026): the IPOs open to apply now must stand out, on Today and on New IPOs.
CHANGE IT    : when you want the open-now cards to look or read differently.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT. Reads the saved IPO ratings only. The tool never applies; the decision is the scorecard's.
*/
import type { IpoScore } from "../types/ipoData";
import { Badge } from "./display";

export type LiveStatus = "open" | "soon" | "closed" | "listed";

/** Today's date in India as YYYY-MM-DD, whatever the PC's own time zone is. */
export function indiaToday(now: Date = new Date()): string {
  return new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Kolkata" }).format(now);
}

/** The bidding dates decide, so a list saved yesterday still shows today's state. */
export function liveStatus(ipo: IpoScore, today: string): LiveStatus {
  if (ipo.status === "Listed" || (ipo.listingDate && ipo.listingDate <= today)) return "listed";
  if (ipo.openDate && ipo.closeDate) {
    if (today < ipo.openDate) return "soon";
    if (today <= ipo.closeDate) return "open";
    return "closed";
  }
  return ipo.status === "Open" ? "open" : ipo.status === "Upcoming" ? "soon" : "closed";
}

export function daysBetween(from: string, to: string): number {
  return Math.round((Date.parse(`${to}T00:00:00Z`) - Date.parse(`${from}T00:00:00Z`)) / 86400000);
}

/** One lot at the top of the price band, in rupees; null when the band or lot is not known. */
export function minimumAmount(ipo: IpoScore): number | null {
  const prices = (ipo.priceBand.match(/\d[\d,]*(\.\d+)?/g) ?? []).map((x) => Number(x.replace(/,/g, "")));
  const top = prices.length ? Math.max(...prices) : NaN;
  return ipo.lot && Number.isFinite(top) && top > 0 ? ipo.lot * top : null;
}

export function closingWords(ipo: IpoScore, today: string): { text: string; tone: "bad" | "warn" | "good" } {
  const left = daysBetween(today, ipo.closeDate);
  if (left <= 0) return { text: "Closes TODAY", tone: "bad" };
  if (left === 1) return { text: "Closes tomorrow", tone: "warn" };
  return { text: `Closes in ${left} days`, tone: "good" };
}

/** Owner (3 Dec 2026): green = APPLY, red = AVOID, everywhere on the IPO screens. Average and Worst are AVOID, so red. */
export const RATING_TONE = { Excellent: "good", "Very Good": "good", Good: "good", Average: "bad", Worst: "bad" } as const;

/** "good" (green) only when the verdict is APPLY; every other IPO, scored or not, is "bad" (red). */
export const decisionTone = (ipo: IpoScore): "good" | "bad" => (ipo.decision === "APPLY" ? "good" : "bad");

function shortDay(iso: string): string {
  const when = new Date(`${iso}T00:00:00Z`);
  return Number.isNaN(when.getTime())
    ? "not known"
    : when.toLocaleDateString("en-IN", { day: "numeric", month: "short", timeZone: "UTC" });
}

export function DecisionWord({ ipo }: { ipo: IpoScore }) {
  if (!ipo.rating && ipo.decision !== "APPLY") return <Badge kind="bad">AVOID until scored</Badge>;
  return <Badge kind={decisionTone(ipo)}>{ipo.decision}</Badge>;
}

/** The address that opens one IPO's full card on the New IPOs screen, from any screen. */
export const ipoAddress = (ipo: IpoScore) => `#ipo/${ipo.folder}`;

/** The IPO's own ipoindex page, where its full facts are (the tool reads it once you save it). */
export const ipoPageLink = (ipo: IpoScore) => ipo.liveSources.find((s) => s.startsWith("https://")) ?? ipo.sources.find((s) => s.startsWith("https://")) ?? "";

/** True when only the list page is saved: most of the 100 points cannot be scored yet. */
export const needsOwnPage = (ipo: IpoScore) => ipo.ownPageSaved === false && ipo.scoredBy.startsWith("Code rules");

/** The score the rating is really based on. A Quick rating uses the share of the points that could be checked
 * (owner's rule, docs/IPO_ANALYSIS_PLAN.md section 8), so "22/100" would wrongly read as a fail: show 71% of 31. */
export function ScoreWords({ ipo }: { ipo: IpoScore }) {
  if (needsOwnPage(ipo)) return <span className="warn-text">Page not saved</span>;
  if (!ipo.assessed) return <span className="soft-text">Not scored</span>;
  const share = Math.round((ipo.total / ipo.assessed) * 100);
  if (ipo.state === "Quick")
    return (
      <span className="score-words" title={`${ipo.total} of the ${ipo.assessed} points that could be checked`}>
        <strong>{share}%</strong> <span className="score-of">of {ipo.assessed} pts checked</span>
      </span>
    );
  if (ipo.state === "Not rated")
    return (
      <span className="score-words" title="Fewer than 30 of the 100 points could be checked, so no rating is given">
        <span className="warn-text">Too little data</span> <span className="score-of">{ipo.assessed} of 100 pts checked</span>
      </span>
    );
  return (
    <span className="score-words" title={`${ipo.assessed} of the 100 points checked`}>
      <strong>{ipo.total}</strong>/100 <span className="score-of">{ipo.assessed < 100 ? `(${ipo.assessed} checked)` : ""}</span>
    </span>
  );
}

/** Highlighted cards for the IPOs whose bidding is open today, closing soonest first. Each whole card opens the IPO. */
export function OpenNowIpos({ ipos, today }: { ipos: IpoScore[]; today: string }) {
  const open = ipos
    .filter((ipo) => liveStatus(ipo, today) === "open")
    .sort((a, b) => a.closeDate.localeCompare(b.closeDate) || a.company.localeCompare(b.company));
  if (open.length === 0) return <p className="note">No IPO is open for bidding today ({shortDay(today)}).</p>;
  return (
    <div className="open-now-grid">
      {open.map((ipo) => {
        const closing = closingWords(ipo, today);
        const amount = minimumAmount(ipo);
        return (
          <a key={ipo.folder} href={ipoAddress(ipo)} className={`open-now ${decisionTone(ipo)}`}
            aria-label={`${ipo.company || ipo.folder}: open its score and reasons`}>
            <span className="open-now-head">
              <span className="live-dot pulse" aria-hidden="true" />
              <span className="open-now-flag">OPEN NOW</span>
              <span className={`open-now-closing ${closing.tone}-text`}>{closing.text}</span>
            </span>
            <span className="open-now-name">{ipo.company || ipo.folder}</span>
            <span className="open-now-sub">
              {ipo.board} · bidding {shortDay(ipo.openDate)} to {shortDay(ipo.closeDate)} · listing {shortDay(ipo.listingDate)}
            </span>
            <span className="mini-fields">
              <span>
                <span className="mini-label">Price band</span>
                <span className="mini-value">{ipo.priceBand || "not known"}</span>
              </span>
              <span>
                <span className="mini-label">1 lot costs</span>
                <span className="mini-value">{amount === null ? "not known" : `Rs ${amount.toLocaleString("en-IN")}`}</span>
              </span>
              <span>
                <span className="mini-label">Score</span>
                <span className="mini-value"><ScoreWords ipo={ipo} /></span>
              </span>
            </span>
            <span className="open-now-foot">
              <DecisionWord ipo={ipo} />
              {ipo.rating && <Badge kind={RATING_TONE[ipo.rating]}>{ipo.rating}</Badge>}
              {ipo.subscription ? (
                <span className="soft-text">Subscribed {ipo.subscription}</span>
              ) : (
                ipo.news?.says.subscription_news && (
                  <span className="soft-text">News: subscribed {ipo.news.says.subscription_news.split(",")[0]}</span>
                )
              )}
              <span className="open-now-go" aria-hidden="true">Details &rarr;</span>
            </span>
          </a>
        );
      })}
    </div>
  );
}
