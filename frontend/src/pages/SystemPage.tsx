/*
SystemPage.tsx

WHAT IT DOES : Shows the real state of this PC's tool: the data download, the strategy test, whether news is being
               collected, and the Stop switch.
WHY NEEDED   : You can see progress without opening files or windows.
CHANGE IT    : when Python reports something new.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8). Real figures from Python, refreshed every few seconds.

It cannot see whether the downloader window is open, so it only says when the last piece was saved.
*/
import { Badge, Card, Field, indiaTime } from "../components/display";
import type { SystemStatus } from "../types/screenData";

const QUIET_MINUTES = 5;

export function minutesBetween(from: string, to: string): number | null {
  const minutes = Math.floor((Date.parse(to) - Date.parse(from)) / 60000);
  return Number.isFinite(minutes) ? Math.max(0, minutes) : null;
}

/** 4056 minutes reads as "2 days 19 hours ago": nobody can read a big number of minutes at a glance. */
export function timeSince(minutes: number | null): string {
  if (minutes === null) return "NOT KNOWN";
  if (minutes < 60) return `${minutes} minute${minutes === 1 ? "" : "s"} ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours} hour${hours === 1 ? "" : "s"} ${minutes % 60} min ago`;
  const days = Math.floor(hours / 24);
  return `${days} day${days === 1 ? "" : "s"} ${hours % 24} hour${hours % 24 === 1 ? "" : "s"} ago`;
}

const TEST = {
  not_run: { kind: "warn", text: "Not tested yet" },
  failed: { kind: "bad", text: "Failed the first period" },
  passed: { kind: "good", text: "Passed the first period (not approval to trade)" },
} as const;

/** Is the news really being collected? Stale when no feed has been read for three rounds. */
export function NewsWatchCard({ status }: { status: SystemStatus }) {
  const watch = status.newsWatch;
  if (!watch)
    return (
      <Card title="News collection">
        <Badge kind="warn">NOT KNOWN: the news watcher has not run here</Badge>
        <p className="note">It runs on the AWS server (AUTO_NEWS_WATCH), not on Open Dashboard.bat. Nothing is shown as collected.</p>
      </Card>
    );
  const since = watch.last_success ? minutesBetween(watch.last_success, status.checkedAt) : null;
  const stale = since === null || since > watch.interval_minutes * 3;
  return (
    <Card title="News collection" tone={stale ? "urgent" : undefined}>
      <Badge kind={stale ? "bad" : watch.feeds_failed > 0 ? "warn" : "good"}>
        {stale ? "NOT COLLECTING: no feed read lately" : watch.feeds_failed > 0 ? "Collecting, some feeds failing" : "Collecting"}
      </Badge>
      <dl className="fields">
        <Field label="Last read a feed" value={watch.last_success ? `${indiaTime(watch.last_success)} (${timeSince(since)})` : "never"} />
        <Field label="New headlines last round" value={watch.new_last} />
        <Field label="New headlines today" value={watch.new_today} />
        <Field label="Feeds failing" value={`${watch.feeds_failed} of ${watch.feeds_total}`} />
        <Field label="Reads again every" value={`${watch.interval_minutes} minutes`} />
      </dl>
      {Object.entries(watch.problems).map(([feed, why]) => (
        <p key={feed} className="warnings">{feed}: {why}</p>
      ))}
      <p className="note">News is collected and saved only. It changes no decision; Gemini is asked only on a high-impact trigger.</p>
    </Card>
  );
}

export function SystemPage({ status }: { status: SystemStatus | null }) {
  if (!status)
    return (
      <>
        <h1>System</h1>
        <Card tone="urgent">
          <p>NOT KNOWN: the tool is not answering. Check that its black window is open.</p>
        </Card>
      </>
    );
  const download = status.download;
  const percent = download && download.needed > 0 ? Math.floor((100 * download.saved) / download.needed) : 0;
  const quiet = download ? minutesBetween(download.lastSavedAt, status.checkedAt) : null;
  const waiting = download && !download.complete;
  const stale = waiting && (quiet === null || quiet >= QUIET_MINUTES);
  const currentVersion = status.strategyTests?.find((t) => t.current)?.version;
  return (
    <>
      <h1>System</h1>
      <p className="note">
        <span className="live-dot" aria-hidden="true" /> Real figures from this PC. Checked {indiaTime(status.checkedAt)}.
      </p>
      <Card title="Price history download (2022 to 2024)">
        {!download && <p>NOT KNOWN: the download records cannot be read.</p>}
        {download && (
          <>
            <p>
              <Badge kind={download.complete ? "good" : "warn"}>{download.complete ? "Complete" : "Not complete"}</Badge>
            </p>
            <div
              className={waiting && !stale ? "progress running" : "progress"}
              role="progressbar"
              aria-label="Pieces saved"
              aria-valuemin={0}
              aria-valuemax={100}
              aria-valuenow={percent}
            >
              <span style={{ width: `${percent}%` }} />
            </div>
            <dl className="fields">
              <Field label="Pieces saved" value={`${download.saved} of ${download.needed} (${percent}%)`} />
              <Field label="Last piece saved" value={indiaTime(download.lastSavedAt)} />
              <Field label="Time since then" value={timeSince(quiet)} />
              <Field label="Stocks not found at Kotak" value={download.stocksNotFound} />
            </dl>
            {stale && (
              <p className="warnings">
                No new piece for a while. The downloader may have stopped: check its window, or run Download Kotak
                History again.
              </p>
            )}
          </>
        )}
      </Card>
      <Card title="Strategy test: opening range breakout">
        {currentVersion && <p className="note">Current rules: {currentVersion}. All versions are on History.</p>}
        {status.strategyTest ? (
          <Badge kind={TEST[status.strategyTest].kind}>{TEST[status.strategyTest].text}</Badge>
        ) : (
          <Badge kind="bad">NOT KNOWN: the test record cannot be read</Badge>
        )}
      </Card>
      <NewsWatchCard status={status} />
      <Card title="Stop switch">
        <Badge kind={status.stopOn ? "bad" : "good"}>
          {status.stopOn ? `STOP IS ON${status.stopReason ? `: ${status.stopReason}` : ""}` : "Stop is off"}
        </Badge>
        <p>
          <a href="#safety">Change it on the Safety screen.</a>
        </p>
      </Card>
    </>
  );
}
