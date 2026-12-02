/*
SystemPage.tsx

WHAT IT DOES : Shows the real state of this PC's tool: the data download, the strategy test and the Stop switch.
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

const TEST = {
  not_run: { kind: "warn", text: "Not tested yet" },
  failed: { kind: "bad", text: "Failed the first period" },
  passed: { kind: "good", text: "Passed the first period (not approval to trade)" },
} as const;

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
              <Field label="Minutes since then" value={quiet ?? "NOT KNOWN"} />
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
        {status.strategyTest ? (
          <Badge kind={TEST[status.strategyTest].kind}>{TEST[status.strategyTest].text}</Badge>
        ) : (
          <Badge kind="bad">NOT KNOWN: the test record cannot be read</Badge>
        )}
      </Card>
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
