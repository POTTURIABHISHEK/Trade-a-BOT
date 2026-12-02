/*
IpoPage.tsx

WHAT IT DOES : The New IPOs section: each IPO's 100-point rating (Excellent, Very Good, Good, Average or Worst),
               APPLY or AVOID, pros and cons, red flags, the score by group and every metric with its note and source.
WHY NEEDED   : The owner wants the rating and its reasons on the IPO panel, judged the same way for every IPO.
CHANGE IT    : when you want this screen to look different. How the rating works: docs/IPO_ANALYSIS_PLAN.md, section 6.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (2 Dec 2026). Reads data/ipo/ratings.json made by ipo_analysis/ipo_scorecard.py. The scores are
               the owner's judgements; the grade limits are not tested on past IPOs. The tool never applies.
*/
import { useCallback, useEffect, useState } from "react";
import { Badge, Card, Field, Reasons, indiaTime } from "../components/display";
import type { DashboardApi } from "../services/dashboardApi";
import { MARKET_SECTIONS } from "../services/marketSections";
import type { IpoList, IpoScore } from "../types/ipoData";
import type { LongTermAnswer } from "../types/longTermData";
import { day } from "./LongTermPage";

const RATING_TONE = {
  Excellent: "good",
  "Very Good": "good",
  Good: "good",
  Average: "warn",
  Worst: "bad",
} as const;
const HOW_TO = [
  "Double-click Save IPO Pages in the project folder. It opens ipoindex.in and the folder data\ipo\inbox.",
  "In Chrome, press Ctrl+S, choose Webpage, HTML Only, and save into that folder: the home page, then each IPO's own page (Details).",
  "Press Refresh below. Open and coming IPOs appear with their score; an IPO without its own page saved stays Not rated.",
  "ipoindex.in's terms forbid automatic collection without their written permission, so the tool reads pages you save. Once they agree, set ipoindex_auto_fetch in config/ipo_sources.toml.",
];
const SCALE = [
  "Excellent: 80 or more. APPLY",
  "Very Good: 70 to 79. APPLY",
  "Good: 60 to 69. APPLY",
  "Average: 45 to 59. AVOID",
  "Worst: under 45. AVOID",
];

/** An IPO without a rating is avoided because its data is missing, not because it is weak: say so. */
function DecisionBadge({ ipo }: { ipo: IpoScore }) {
  if (!ipo.rating && ipo.decision !== "APPLY") return <Badge kind="warn">AVOID until scored</Badge>;
  return <Badge kind={ipo.decision === "APPLY" ? "good" : "bad"}>{ipo.decision}</Badge>;
}

function RatingBadges({ ipo }: { ipo: IpoScore }) {
  return (
    <p>
      {ipo.rating ? (
        <Badge kind={RATING_TONE[ipo.rating]}>{ipo.rating}</Badge>
      ) : (
        <Badge kind="plain">Not rated</Badge>
      )}{" "}
      <DecisionBadge ipo={ipo} />{" "}
      <Badge kind="plain">{ipo.state}</Badge>
    </p>
  );
}

const STATUS_WORDS: Record<string, string> = {
  Open: "Open now: you can apply",
  Upcoming: "Opening soon (pre-apply)",
  Closed: "Closed, not listed yet",
  Listed: "Listed",
};
const STATUS_ORDER = ["Open", "Upcoming", "Closed", "Listed"];

/** One line per IPO: the answer at a glance. */
function SummaryTable({ ipos }: { ipos: IpoScore[] }) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>IPO</th>
            <th>Status</th>
            <th>Bidding</th>
            <th>Score</th>
            <th>Rating</th>
            <th>Decision</th>
          </tr>
        </thead>
        <tbody>
          {ipos.map((ipo) => (
            <tr key={ipo.folder}>
              <td>
                <button
                  type="button"
                  className="link-button"
                  onClick={() =>
                    document
                      .getElementById(`ipo-${ipo.folder}`)
                      ?.scrollIntoView({ behavior: "smooth" })
                  }
                >
                  {ipo.company || ipo.folder}
                </button>
                <div className="note">{ipo.board}</div>
              </td>
              <td>
                {ipo.status === "Open"
                  ? "Open now"
                  : ipo.status === "Upcoming"
                    ? "Opening soon"
                    : ipo.status}
              </td>
              <td>
                {day(ipo.openDate)} to {day(ipo.closeDate)}
              </td>
              <td>
                {ipo.assessed
                  ? `${ipo.total} / ${ipo.assessed} scored`
                  : "not scored"}
              </td>
              <td>
                {ipo.rating ? (
                  <Badge kind={RATING_TONE[ipo.rating]}>{ipo.rating}</Badge>
                ) : (
                  <Badge kind="plain">Not rated</Badge>
                )}
              </td>
              <td>
                <DecisionBadge ipo={ipo} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function IpoCard({ ipo }: { ipo: IpoScore }) {
  const scored = ipo.metrics.filter((m) => m.score !== null);
  const missing = ipo.metrics.filter((m) => m.score === null);
  return (
    <div id={`ipo-${ipo.folder}`}>
      <Card title={ipo.company || ipo.folder}>
        <RatingBadges ipo={ipo} />
        <p className="note">
          Scored by: <strong>{ipo.scoredBy}</strong>
          {ipo.scoredBy.startsWith("ChatGPT") &&
            " (an AI draft: check the sources before you apply)"}
        </p>
        {ipo.subscription && <p>Subscription: {ipo.subscription}</p>}
        <p>
          <strong>{ipo.total} / 100</strong>{" "}
          <span className="note">
            ({ipo.assessed} of 100 points scored; {ipo.reason})
          </span>
        </p>
        <div className="progress" aria-hidden="true">
          <span
            style={{ width: `${Math.min(100, Math.max(0, ipo.total))}%` }}
          />
        </div>
        {ipo.summary && <p>{ipo.summary}</p>}
        <dl className="fields">
          <Field label="Board" value={ipo.board || "not known"} />
          <Field label="Status" value={ipo.status || "not known"} />
          <Field label="Price band" value={ipo.priceBand || "not known"} />
          <Field
            label="Lot"
            value={ipo.lot ? `${ipo.lot} shares` : "not known"}
          />
          <Field
            label="Issue size"
            value={
              ipo.issueSizeCrore
                ? `Rs ${ipo.issueSizeCrore} crore`
                : "not known"
            }
          />
          <Field
            label="Open to close"
            value={`${day(ipo.openDate)} to ${day(ipo.closeDate)}`}
          />
          <Field label="Listing" value={day(ipo.listingDate)} />
          <Field
            label="Long-term view"
            value={
              ipo.longTermView === null ? "not known" : `${ipo.longTermView}%`
            }
          />
          <Field
            label="Listing-gain view"
            value={
              ipo.listingView === null ? "not known" : `${ipo.listingView}%`
            }
          />
        </dl>
        <p className="note">
          The two views are the share of scored points earned in the groups that
          matter for each aim. They are for reading only; the decision uses all
          100 points.
        </p>
        <h3>Pros</h3>
        {ipo.pros.length ? (
          <Reasons items={ipo.pros} />
        ) : (
          <p className="note">None scored as strong.</p>
        )}
        <h3>Cons</h3>
        {ipo.cons.length ? (
          <Reasons items={ipo.cons} />
        ) : (
          <p className="note">None scored as weak.</p>
        )}
        {ipo.unknownRedFlags.length > 0 && (
          <p role="alert" className="reply not-done">
            Unknown red-flag names in the scorecard, not counted:{" "}
            {ipo.unknownRedFlags.join(", ")}
          </p>
        )}
        <details>
          <summary>Score by group</summary>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Group</th>
                  <th>Earned</th>
                  <th>Scored</th>
                  <th>Most</th>
                </tr>
              </thead>
              <tbody>
                {ipo.groups.map((g) => (
                  <tr key={g.group}>
                    <td>{g.group}</td>
                    <td>{g.earned}</td>
                    <td>{g.assessed}</td>
                    <td>{g.most}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
        <details>
          <summary>Every metric ({scored.length} scored)</summary>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Metric</th>
                  <th>Score</th>
                  <th>Why</th>
                  <th>Source</th>
                </tr>
              </thead>
              <tbody>
                {scored.map((m) => (
                  <tr key={m.key}>
                    <td>{m.label}</td>
                    <td>
                      {m.score}/{m.most}
                    </td>
                    <td>{m.note}</td>
                    <td>{m.source}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
        {missing.length > 0 && (
          <details>
            <summary>
              Not yet scored ({missing.reduce((s, m) => s + m.most, 0)} points)
            </summary>
            <Reasons
              items={missing.map((m) => `${m.group}: ${m.label} (${m.most})`)}
            />
          </details>
        )}
        {ipo.sources.length > 0 && (
          <details>
            <summary>Sources</summary>
            <Reasons items={ipo.sources} />
          </details>
        )}
        <p className="note">
          Scored on {day(ipo.scoredOn)}. Scores are judgements, not checked by
          the tool.
        </p>
      </Card>
    </div>
  );
}

export function IpoPage({
  api,
  onLoggedOut,
}: {
  api: DashboardApi;
  onLoggedOut: () => void;
}) {
  const section = MARKET_SECTIONS.ipo;
  const [list, setList] = useState<LongTermAnswer<IpoList> | null>(null);
  const [asked, setAsked] = useState<string | null>(null);

  const load = useCallback(async () => {
    const answer = await api.ipoList();
    if (answer.kind === "logged_out") onLoggedOut();
    setList(answer);
    // onLoggedOut is a new function each time; the list must not be fetched again for that
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [api]);

  useEffect(() => {
    void load();
  }, [load]);

  const running = list?.kind === "ok" && list.data.refresh?.state === "running";
  useEffect(() => {
    if (!running) return;
    const timer = window.setInterval(() => void load(), 10000);
    return () => window.clearInterval(timer);
  }, [running, load]);

  const refresh = async () => {
    const result = await api.ipoRefresh();
    setAsked(result.message);
    await load();
  };

  return (
    <>
      <h1>{section.title}</h1>
      <p className="note">{section.covers}</p>
      <Card>
        <p>
          <Badge kind="warn">{section.state}</Badge>{" "}
          <Badge kind="plain">No suggestions</Badge>
        </p>
        <p className="note">
          Quick: rated on the points the saved page allows (at least 30), scaled to 100. Each IPO is rated on 100 points in 10 groups, then red flags: a
          critical flag makes it Worst, and each major flag lowers it one step.
          Good and above is APPLY; Average and Worst is AVOID. The limits have
          not been tested on past IPOs, and nothing here predicts allotment or
          the listing price. The tool never applies.
        </p>
        <details>
          <summary>The rating scale</summary>
          <Reasons items={SCALE} />
        </details>
        <details>
          <summary>How to bring in today's IPOs</summary>
          <Reasons items={HOW_TO} />
        </details>
        <p>
          <button
            type="button"
            className="primary"
            onClick={() => void refresh()}
            disabled={running}
          >
            {running ? "Refreshing..." : "Refresh (read saved pages)"}
          </button>
        </p>
        {list?.kind === "ok" && (
          <p className="note">
            Live list fetched:{" "}
            {list.data.liveFetchedAt
              ? indiaTime(list.data.liveFetchedAt)
              : "never"}
            .{" "}
            {list.data.refresh &&
              `Last refresh (${list.data.refresh.state}, ${indiaTime(list.data.refresh.at)}): ${list.data.refresh.message}`}
          </p>
        )}
        {asked && (
          <p role="status" className="note">
            {asked}
          </p>
        )}
      </Card>
      {list === null && (
        <p className="note">Reading the saved IPO ratings...</p>
      )}
      {list?.kind === "no_answer" && (
        <p role="alert" className="reply not-done">
          The tool did not answer, so no ratings can be shown. Check that its
          black window is open.
        </p>
      )}
      {list?.kind === "missing" && (
        <Card title="No IPO ratings yet">
          <p>{list.message}</p>
        </Card>
      )}
      {list?.kind === "ok" && (
        <>
          {list.data.problems.length > 0 && (
            <p role="alert" className="reply not-done">
              {list.data.problems.join(" ")}
            </p>
          )}
          {list.data.ipos.length === 0 && (
            <p className="note">No IPOs yet. Press Refresh live IPOs.</p>
          )}
          {list.data.ipos.length > 0 && (
            <Card title="At a glance">
              <SummaryTable ipos={list.data.ipos} />
            </Card>
          )}
          {STATUS_ORDER.map((status) => {
            const group = list.data.ipos.filter(
              (ipo) => (ipo.status || "Listed") === status,
            );
            return (
              group.length > 0 && (
                <section key={status}>
                  <h2>{STATUS_WORDS[status]}</h2>
                  {group.map((ipo) => (
                    <IpoCard key={ipo.folder} ipo={ipo} />
                  ))}
                </section>
              )
            );
          })}
          {list.data.ipos
            .filter((ipo) => !STATUS_ORDER.includes(ipo.status))
            .map((ipo) => (
              <IpoCard key={ipo.folder} ipo={ipo} />
            ))}
        </>
      )}
      <Card title="Still needed">
        <Reasons items={[...section.stillNeeded]} />
      </Card>
    </>
  );
}
