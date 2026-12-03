/*
IpoPage.tsx

WHAT IT DOES : The New IPOs section: how many IPOs are found and scored (and why the rest are not), the IPOs open to
               apply today, one table of every IPO, and each IPO's 100-point rating (Excellent, Very Good, Good,
               Average or Worst), APPLY or AVOID, pros and cons, red flags and every metric with its note and source.
WHY NEEDED   : The owner wants the rating and its reasons on the IPO panel, judged the same way for every IPO, and
               every IPO shown must open when clicked (2 Dec 2026).
CHANGE IT    : when you want this screen to look different. How the rating works: docs/IPO_ANALYSIS_PLAN.md, section 6.
BUILD STAGE  : 8 (Controller, dashboard, reports)
               The IPOs open to apply today are highlighted at the top (components/IpoOpenNow.tsx).
               The address #ipo/<folder> opens that IPO's card, so Today and the table link straight to it.
STATUS       : BUILT (2 Dec 2026). Reads data/ipo/ratings.json made by ipo_analysis/ipo_scorecard.py. The scores are
               the owner's judgements; the grade limits are not tested on past IPOs. The tool never applies.
*/
import { useCallback, useEffect, useState } from "react";
import { Badge, Card, Field, Reasons, indiaTime } from "../components/display";
import {
  closingWords,
  DecisionWord,
  decisionTone,
  indiaToday,
  ipoAddress,
  ipoPageLink,
  liveStatus,
  minimumAmount,
  needsOwnPage,
  OpenNowIpos,
  RATING_TONE,
  ScoreWords,
  type LiveStatus,
} from "../components/IpoOpenNow";
import type { DashboardApi } from "../services/dashboardApi";
import { MARKET_SECTIONS } from "../services/marketSections";
import type { IpoList, IpoScore, IpoTrackRecord } from "../types/ipoData";
import type { LongTermAnswer } from "../types/longTermData";
import { day } from "./LongTermPage";

const HOW_TO = [
  "Double-click Save IPO Pages in the project folder. It opens ipoindex.in and the folder data\\ipo\\inbox.",
  "In Chrome, press Ctrl+S, choose Webpage, HTML Only, and save into that folder: the home page, then each IPO's own page (Details).",
  "Press Refresh. Open and coming IPOs appear with their score; an IPO without its own page saved stays Not rated.",
  "ipoindex.in's terms forbid automatic collection without their written permission, so the tool reads pages you save. Once they agree, set ipoindex_auto_fetch in config/ipo_sources.toml.",
];
const SCALE = [
  "Excellent: 80 or more. APPLY",
  "Very Good: 70 to 79. APPLY",
  "Good: 60 to 69. APPLY",
  "Average: 45 to 59. AVOID",
  "Worst: under 45. AVOID",
];

const STATUS_WORDS: Record<LiveStatus, string> = {
  open: "Open now: you can apply",
  soon: "Opening soon",
  closed: "Closed, not listed yet",
  listed: "Listed",
};
const STATUS_ORDER: LiveStatus[] = ["open", "soon", "closed", "listed"];
// green and red are kept for APPLY and AVOID, so the status badges stay plain
const STATUS_BADGE = { open: "plain", soon: "plain", closed: "plain", listed: "plain" } as const;

const rupees = (amount: number | null) => (amount === null ? "not known" : `Rs ${amount.toLocaleString("en-IN")}`);

/** Opens one IPO's card and brings it into view. */
function openCard(folder: string): boolean {
  const box = document.getElementById(`ipo-${folder}`);
  if (!box) return false;
  if (box instanceof HTMLDetailsElement) box.open = true;
  box.scrollIntoView?.({ behavior: "smooth", block: "start" });
  return true;
}
/** The IPO named in the address (#ipo/<folder>), or "" */
const wantedFolder = () => decodeURIComponent(window.location.hash.replace(/^#ipo\/?/, ""));

function RatingBadges({ ipo }: { ipo: IpoScore }) {
  return (
    <p>
      {ipo.rating ? <Badge kind={RATING_TONE[ipo.rating]}>{ipo.rating}</Badge> : <Badge kind="plain">Not rated</Badge>}{" "}
      <DecisionWord ipo={ipo} /> <Badge kind="plain">{ipo.state}</Badge>
    </p>
  );
}

/** Says plainly why an IPO has no real score yet, and how to give it one. */
function PageMissing({ ipo }: { ipo: IpoScore }) {
  const link = ipoPageLink(ipo);
  return (
    <div className="page-missing">
      {ipo.documentProblem ? (
        <>
          <strong>Its offer document was found, but the figures could not be read safely:</strong>{" "}
          {ipo.documentProblem}. Nothing was guessed. The PDF is in data\ipo\{ipo.folder}\offer_document.pdf.{" "}
        </>
      ) : (
        <>
          <strong>Not scored yet: no official document found.</strong> SME issues are filed with NSE Emerge or BSE SME,
          not SEBI. The tool looks on the lead managers&apos; websites listed in config\ipo_sources.toml (when SME
          fetching is on); this IPO&apos;s lead manager may not be listed yet.{" "}
        </>
      )}
      Only {ipo.assessed} of the 100 points are known. You can download its <strong>RHP PDF</strong> (from the lead
      manager&apos;s or the company&apos;s website) into data\ipo\inbox, any file name, then press Refresh: it is
      read by itself.{" "}
      {link && (
        <a href={link} target="_blank" rel="noopener noreferrer">
          Open {ipo.company || ipo.folder}'s page on ipoindex.in
        </a>
      )}
    </div>
  );
}

/** One line per IPO: the answer at a glance. The name opens the IPO's card. */
function SummaryTable({ ipos, today }: { ipos: IpoScore[]; today: string }) {
  return (
    <div className="table-wrap">
      <table className="ipo-table">
        <thead>
          <tr>
            <th>IPO</th>
            <th>Status</th>
            <th>Bidding</th>
            <th className="num">1 lot costs</th>
            <th>Score</th>
            <th>Decision</th>
          </tr>
        </thead>
        <tbody>
          {ipos.map((ipo) => {
            const now = liveStatus(ipo, today);
            return (
              <tr key={ipo.folder} className={`row-${decisionTone(ipo)}${now === "open" ? " row-open" : ""}`}>
                <td>
                  <a className="row-link" href={ipoAddress(ipo)}>
                    {ipo.company || ipo.folder}
                  </a>
                  <div className="note">{ipo.board}</div>
                </td>
                <td>
                  <Badge kind={STATUS_BADGE[now]}>{now === "open" ? "OPEN NOW" : STATUS_WORDS[now]}</Badge>
                  {now === "open" && (
                    <div className={`note ${closingWords(ipo, today).tone}-text`}>{closingWords(ipo, today).text}</div>
                  )}
                </td>
                <td className="nowrap">
                  {day(ipo.openDate)} to {day(ipo.closeDate)}
                </td>
                <td className="num">{rupees(minimumAmount(ipo))}</td>
                <td className="nowrap">
                  <ScoreWords ipo={ipo} />
                  {ipo.rating && (
                    <>
                      {" "}
                      <Badge kind={RATING_TONE[ipo.rating]}>{ipo.rating}</Badge>
                    </>
                  )}
                </td>
                <td>
                  <DecisionWord ipo={ipo} />
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

const ago = (iso: string) => {
  const hours = (Date.now() - Date.parse(iso)) / 3600000;
  if (!Number.isFinite(hours)) return "";
  return hours < 1 ? "under 1 hour ago" : hours < 48 ? `${Math.round(hours)} h ago` : `${Math.round(hours / 24)} days ago`;
};

/** The latest headlines about the IPO, newest first. For reading only: news never changes the score. */
function IpoNewsList({ ipo }: { ipo: IpoScore }) {
  const items = ipo.news?.items ?? [];
  if (!items.length) return <p className="note">No news headlines found yet.</p>;
  return (
    <>
      {ipo.news?.says.subscription_news && (
        <p className="note">
          <strong>Subscription in the news:</strong> {ipo.news.says.subscription_news} (not official; not used in the score)
        </p>
      )}
      <ul className="news-list">
        {items.map((h) => (
          <li key={h.link || h.title}>
            <a href={webLink(h.link)} target="_blank" rel="noopener noreferrer">
              {h.title.replace(/ - [^-]+$/, "")}
            </a>
            <span className="soft-text">
              {" "}
              {h.source}
              {h.published && ` · ${ago(h.published)}`}
            </span>
          </li>
        ))}
      </ul>
      <p className="note">Headlines from Google News, read {ipo.news?.readAt ? ago(ipo.news.readAt) : "not yet"}. Reading only.</p>
    </>
  );
}

/** What Gemini added: its plain-words reading, the live check, and how its document scores were checked. */
function GeminiPart({ ipo }: { ipo: IpoScore }) {
  const live = ipo.aiLive ?? {};
  const sub = live.subscription;
  const review = ipo.aiReview;
  return (
    <>
      {ipo.aiExplanation && (
        <p className="ai-explanation">
          <strong>In plain words (Gemini):</strong> {ipo.aiExplanation}{" "}
          <span className="note">The score decides, not this text.</span>
        </p>
      )}
      {sub && (
        <p>
          <strong>
            Subscription (Gemini search): {sub.overall}x overall
            {sub.qib !== null && `, QIB ${sub.qib}x`}
            {sub.nii !== null && `, NII ${sub.nii}x`}
            {sub.retail !== null && `, Retail ${sub.retail}x`}
          </strong>{" "}
          <span className="note">
            {sub.asOf && `as of ${sub.asOf}, `}source{" "}
            <a href={webLink(sub.source)} target="_blank" rel="noopener noreferrer">
              {sub.source.replace(/^https:\/\/(www\.)?/, "").split("/")[0]}
            </a>
          </span>
        </p>
      )}
      {live.anchors && (
        <p className="note">
          Anchor investors: {live.anchors.text} (
          <a href={webLink(live.anchors.source)} target="_blank" rel="noopener noreferrer">
            source
          </a>
          )
        </p>
      )}
      {live.problem && <p className="note">Live check not done: {live.problem}.</p>}
      {review && (
        <p className="note">
          Gemini read the {review.document} on {day(review.reviewedAt.slice(0, 10))}: {review.kept} score(s) kept, each
          with a quote found in the document
          {review.dropped.length > 0 && `; ${review.dropped.length} thrown away because their quote was not found`}.
        </p>
      )}
    </>
  );
}

/** Only a plain https web address may become a link: text from news feeds and Gemini is never trusted. */
const webLink = (url: string) => (/^https:\/\/[^\s"'<>]+$/i.test(url) ? url : undefined);

const percent = (value: number) => `${value > 0 ? "+" : ""}${value.toFixed(1)}%`;
/** Owner (3 Dec 2026): a gain shows green, a loss red. */
const gainTone = (value: number | null | undefined) => (!value ? "" : value > 0 ? "up" : "down");

/** The panel's past verdicts against what happened on the listing day (NSE's official daily file). */
function TrackRecordTable({ record }: { record: IpoTrackRecord }) {
  if (!record.ipos.length)
    return (
      <p className="note">
        No verdicts on record yet. Each IPO's verdict is recorded when bidding closes, and its listing-day price is added
        from NSE's daily file.
      </p>
    );
  const line = (decision: "APPLY" | "AVOID") => {
    const s = record.summary[decision];
    return s && s.count
      ? (
          <>
            {decision}: {s.count} listed, average{" "}
            <strong className={gainTone(s.averageCloseGainPercent)}>{percent(s.averageCloseGainPercent ?? 0)}</strong> at the
            first close, {s.listedAboveIssue} above the issue price
          </>
        )
      : `${decision}: none listed yet`;
  };
  return (
    <>
      <p className="note">
        {line("APPLY")}. {line("AVOID")}. A handful of listings proves nothing; the comparison grows more useful with
        every IPO.
      </p>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>IPO</th>
              <th>Verdict</th>
              <th>Issue price</th>
              <th>Listing day</th>
              <th>Open</th>
              <th>Close</th>
            </tr>
          </thead>
          <tbody>
            {record.ipos.map((e) => (
              <tr key={e.folder}>
                <td>{e.company}</td>
                <td>
                  <Badge kind={e.decision === "APPLY" ? "good" : "bad"}>{e.decision}</Badge>{" "}
                  <span className="note">
                    ({e.rating ?? "Not rated"}, {e.state})
                  </span>
                </td>
                <td>{e.issuePrice ? `Rs ${e.issuePrice}` : "not known"}</td>
                <td>{day(e.listingDate)}</td>
                {e.listing ? (
                  <>
                    <td className={gainTone(e.listing.openGainPercent)}>
                      Rs {e.listing.open} ({percent(e.listing.openGainPercent)})
                    </td>
                    <td className={`strong ${gainTone(e.listing.closeGainPercent)}`}>
                      Rs {e.listing.close} ({percent(e.listing.closeGainPercent)})
                    </td>
                  </>
                ) : (
                  <td colSpan={2} className="note">
                    {e.problem ?? "not listed yet"}
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="note">Prices from NSE's official daily files (bhavcopy). Shares listed only on BSE are not found.</p>
    </>
  );
}

function IpoCard({ ipo, open }: { ipo: IpoScore; open: boolean }) {
  const scored = ipo.metrics.filter((m) => m.score !== null);
  const missing = ipo.metrics.filter((m) => m.score === null);
  const amount = minimumAmount(ipo);
  return (
    <details id={`ipo-${ipo.folder}`} className={`ipo-card card ${decisionTone(ipo)}${open ? " open-ipo" : ""}`}>
      <summary>
        <span className="ipo-card-title">{ipo.company || ipo.folder}</span>
        <span className="ipo-card-facts">
          {ipo.board} · {day(ipo.openDate)} to {day(ipo.closeDate)} · {ipo.priceBand || "price not known"}
          {amount !== null && ` · 1 lot Rs ${amount.toLocaleString("en-IN")}`}
        </span>
        <span className="ipo-card-badges">
          <ScoreWords ipo={ipo} /> <DecisionWord ipo={ipo} />
        </span>
      </summary>
      <div>
        {needsOwnPage(ipo) && <PageMissing ipo={ipo} />}
        <RatingBadges ipo={ipo} />
        {ipo.foundOnSebi && (
          <p className="note">
            <Badge kind="plain">Found on SEBI</Badge> The tool found this IPO in SEBI's list of new filings by itself.
          </p>
        )}
        {ipo.priceBandFrom && (
          <p className="note">Price band taken from a news headline: "{ipo.priceBandFrom}"</p>
        )}
        <p className="note">
          Scored by: <strong>{ipo.scoredBy}</strong>
          {ipo.scoredBy.startsWith("Gemini") && " (an AI draft: check the sources before you apply)"}
        </p>
        <GeminiPart ipo={ipo} />
        {ipo.news?.says.subscription_news && (
          <p>
            <strong>Latest subscription (news): {ipo.news.says.subscription_news.split(",")[0]}</strong>{" "}
            <span className="note">from a headline, refreshed every hour; not official</span>
          </p>
        )}
        {ipo.subscription && <p>Subscription on your saved page: {ipo.subscription}</p>}
        <p>
          <strong>{ipo.total} / 100</strong>{" "}
          <span className="note">
            ({ipo.assessed} of 100 points scored; {ipo.reason})
          </span>
        </p>
        <div className="progress" aria-hidden="true">
          <span style={{ width: `${Math.min(100, Math.max(0, ipo.total))}%` }} />
        </div>
        {ipo.summary && <p>{ipo.summary}</p>}
        <dl className="fields">
          <Field label="Board" value={ipo.board || "not known"} />
          <Field label="Status" value={ipo.status || "not known"} />
          <Field label="Price band" value={ipo.priceBand || "not known"} />
          <Field label="Lot" value={ipo.lot ? `${ipo.lot} shares` : "not known"} />
          <Field label="1 lot costs" value={rupees(amount)} />
          <Field label="Issue size" value={ipo.issueSizeCrore ? `Rs ${ipo.issueSizeCrore} crore` : "not known"} />
          <Field label="Open to close" value={`${day(ipo.openDate)} to ${day(ipo.closeDate)}`} />
          <Field label="Listing" value={day(ipo.listingDate)} />
          <Field label="Long-term view" value={ipo.longTermView === null ? "not known" : `${ipo.longTermView}%`} />
          <Field label="Listing-gain view" value={ipo.listingView === null ? "not known" : `${ipo.listingView}%`} />
        </dl>
        <p className="note">
          The two views are the share of scored points earned in the groups that matter for each aim. They are for
          reading only; the decision uses all 100 points.
        </p>
        <h3>Latest news</h3>
        <IpoNewsList ipo={ipo} />
        <div className="pros-cons">
          <div>
            <h3>Pros</h3>
            {ipo.pros.length ? <Reasons items={ipo.pros} /> : <p className="note">None scored as strong.</p>}
          </div>
          <div>
            <h3>Cons</h3>
            {ipo.cons.length ? <Reasons items={ipo.cons} /> : <p className="note">None scored as weak.</p>}
          </div>
        </div>
        {ipo.unknownRedFlags.length > 0 && (
          <p role="alert" className="reply not-done">
            Unknown red-flag names in the scorecard, not counted: {ipo.unknownRedFlags.join(", ")}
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
            <summary>Not yet scored ({missing.reduce((s, m) => s + m.most, 0)} points)</summary>
            <Reasons items={missing.map((m) => `${m.group}: ${m.label} (${m.most})`)} />
          </details>
        )}
        {ipo.sources.length > 0 && (
          <details>
            <summary>Sources</summary>
            <Reasons items={ipo.sources} />
          </details>
        )}
        <p className="note">
          Scored on {day(ipo.scoredOn)}. Scores are judgements. Gemini's scores were checked only for their quote being
          in the document, not for the judgement itself.
        </p>
      </div>
    </details>
  );
}

export function IpoPage({ api, onLoggedOut }: { api: DashboardApi; onLoggedOut: () => void }) {
  const section = MARKET_SECTIONS.ipo;
  const [list, setList] = useState<LongTermAnswer<IpoList> | null>(null);
  const [asked, setAsked] = useState<string | null>(null);
  const today = indiaToday();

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
    // while a refresh runs, look every 3 seconds; otherwise every 5 minutes (the tool refreshes by itself hourly)
    const timer = window.setInterval(() => void load(), running ? 3000 : 300000);
    return () => window.clearInterval(timer);
  }, [running, load]);

  const refresh = async () => {
    const result = await api.ipoRefresh();
    setAsked(result.message);
    await load();
  };

  // open the IPO named in the address: on arrival from another screen, and on every click here
  const ready = list?.kind === "ok";
  useEffect(() => {
    if (!ready) return;
    const follow = () => {
      const folder = wantedFolder();
      if (folder) window.requestAnimationFrame(() => openCard(folder));
    };
    follow();
    window.addEventListener("hashchange", follow);
    return () => window.removeEventListener("hashchange", follow);
  }, [ready]);

  const ipos = list?.kind === "ok" ? list.data.ipos : [];
  const waiting = ipos.filter(needsOwnPage);
  const rated = ipos.filter((i) => i.rating !== null);

  return (
    <>
      <h1>{section.title}</h1>
      <p className="note">
        <Badge kind="warn">{section.state}</Badge> <Badge kind="plain">No suggestions</Badge> {section.covers}. Click any
        IPO to open its pros, cons and every score.
      </p>

      <Card title="IPO data">
        {list?.kind === "ok" && (
          <div className="ipo-counts">
            <div>
              <span className="count-value">{ipos.length}</span>
              <span className="count-label">IPOs found</span>
            </div>
            <div className="good">
              <span className="count-value">{rated.length}</span>
              <span className="count-label">Scored and rated</span>
            </div>
            <div>
              <span className="count-value">{ipos.filter((i) => i.scoredBy.includes("SEBI")).length}</span>
              <span className="count-label">Official SEBI figures</span>
            </div>
            <div className={waiting.length ? "warn" : undefined}>
              <span className="count-value">{waiting.length}</span>
              <span className="count-label">Need their page (SME)</span>
            </div>
            <div className="ipo-refresh">
              <button type="button" className="primary inline" onClick={() => void refresh()} disabled={running}>
                {running ? "Loading..." : "Refresh (SEBI + saved pages)"}
              </button>
              <span className="note">
                {list.data.refresh ? `Last update ${indiaTime(list.data.refresh.at)}` : "Not read yet"}. Updates by
                itself every hour and when the day changes: SEBI, news, saved pages.
              </span>
            </div>
          </div>
        )}
        {list?.kind === "ok" && list.data.refresh?.state === "failed" && (
          <p role="alert" className="reply not-done">
            Last refresh failed: {list.data.refresh.message}
          </p>
        )}
        {asked && (
          <p role="status" className="note">
            {asked}
          </p>
        )}
        {waiting.length > 0 && (
          <div className="page-missing">
            <strong>
              Why {waiting.length === 1 ? "1 IPO has" : `${waiting.length} IPOs have`} no score yet: no SEBI filing was found
              for {waiting.length === 1 ? "it" : "them"}.
            </strong>{" "}
            Refresh loads every main-board IPO's official figures from its SEBI prospectus by itself. SME issues are
            filed with NSE Emerge or BSE SME instead, and those sites do not allow automatic downloading. For each IPO
            below, download its <strong>RHP PDF</strong> once in your browser (from the exchange's IPO page or the lead
            manager's website) into <code>data\ipo\inbox</code>, any file name: the tool finds the company name inside
            and reads the official figures the same way as SEBI's. Saving its ipoindex page there also helps
            (subscription and GMP). Then press Refresh.
            <ul className="page-list">
              {waiting.map((ipo) => (
                <li key={ipo.folder}>
                  <a href={ipoPageLink(ipo)} target="_blank" rel="noopener noreferrer">
                    {ipo.company || ipo.folder}
                  </a>{" "}
                  <span className="soft-text">
                    {liveStatus(ipo, today) === "open" ? "open now" : `opens ${day(ipo.openDate)}`}
                  </span>
                </li>
              ))}
            </ul>
          </div>
        )}
        <details>
          <summary>How the rating works</summary>
          <p className="note">
            Each IPO is rated on 100 points in 10 groups, then red flags: a critical flag makes it Worst, and each major
            flag lowers it one step. Good and above is APPLY; Average and Worst is AVOID; an IPO not scored stays AVOID
            until scored. The limits have not been tested on past IPOs, and nothing here predicts allotment or the
            listing price. The tool never applies.
          </p>
          <Reasons items={SCALE} />
        </details>
        <details>
          <summary>How to bring in today's IPOs</summary>
          <Reasons items={HOW_TO} />
        </details>
      </Card>

      {list === null && <p className="note">Reading the saved IPO ratings...</p>}
      {list?.kind === "no_answer" && (
        <p role="alert" className="reply not-done">
          The tool did not answer, so no ratings can be shown. Check that its black window is open.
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
          {ipos.length === 0 && <p className="note">No IPOs yet. Save the pages, then press Refresh.</p>}
          <Card title="Open to apply now">
            <OpenNowIpos ipos={ipos} today={today} />
          </Card>
          {ipos.length > 0 && (
            <Card title="Every IPO at a glance">
              <SummaryTable ipos={ipos} today={today} />
            </Card>
          )}
          {STATUS_ORDER.map((status) => {
            const group = ipos.filter((ipo) => liveStatus(ipo, today) === status);
            return (
              group.length > 0 && (
                <section key={status} className="ipo-group">
                  <h2>
                    {STATUS_WORDS[status]} ({group.length})
                  </h2>
                  {group.map((ipo) => (
                    <IpoCard key={ipo.folder} ipo={ipo} open={status === "open"} />
                  ))}
                </section>
              )
            );
          })}
          <Card title="How past verdicts did">
            <TrackRecordTable record={list.data.trackRecord ?? { ipos: [], summary: {} }} />
          </Card>
        </>
      )}
      <Card title="Still needed">
        <Reasons items={[...section.stillNeeded]} />
      </Card>
    </>
  );
}
