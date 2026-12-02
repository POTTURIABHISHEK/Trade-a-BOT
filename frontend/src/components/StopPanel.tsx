/*
StopPanel.tsx

WHAT IT DOES : Shows whether Stop is on, and asks to switch it on or to resume.
WHY NEEDED   : Stopping must be quick and clear, and resuming must be hard to do by accident.
CHANGE IT    : when you want to change the steps for stop or resume.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8). Works the tool's real Stop switch on this PC. It does not touch the broker.

The screen never changes the Stop state by itself. It shows only what the data source reports.
*/
import { useState } from "react";
import type { ScreenDataSource } from "../services/screenDataSource";
import type { Safety } from "../types/screenData";
import { Badge, Card } from "./display";

export function StopPanel({ safety, source }: { safety: Safety; source: ScreenDataSource }) {
  const [reason, setReason] = useState("");
  const [word, setWord] = useState("");
  const [reply, setReply] = useState<{ done: boolean; message: string } | null>(null);
  const [busy, setBusy] = useState(false);

  const send = async (request: () => Promise<{ done: boolean; message: string }>) => {
    setBusy(true);
    setReply(null);
    setReply(await request());
    setBusy(false);
  };

  return (
    <Card title="Stop switch" tone={safety.stopOn === false ? undefined : "urgent"}>
      <p>
        {safety.stopOn === null && <Badge kind="bad">NOT KNOWN: treat as stopped</Badge>}
        {safety.stopOn === true && <Badge kind="bad">STOP IS ON{safety.stopReason ? `: ${safety.stopReason}` : ""}</Badge>}
        {safety.stopOn === false && <Badge kind="good">Stop is off</Badge>}
      </p>
      <p className="note">
        Stop blocks new trades. It does not close open trades, and exits and stop-losses stay allowed. This is the
        real switch of this tool on this PC. It does not touch your broker or your old tool.
      </p>
      <label>
        Reason
        <input value={reason} onChange={(e) => setReason(e.target.value)} maxLength={200} />
      </label>
      <div className="buttons">
        {/* One press, with no extra question: stopping is the safe direction. */}
        <button type="button" className="stop" disabled={busy} onClick={() => send(() => source.requestStop(reason))}>
          {busy ? "Waiting for Python..." : "Stop new trades"}
        </button>
      </div>
      {safety.stopOn !== false && (
        <>
          <label>
            To resume, give a reason above and type RESUME
            <input value={word} onChange={(e) => setWord(e.target.value)} autoComplete="off" />
          </label>
          <div className="buttons">
            <button
              type="button"
              disabled={busy || word !== "RESUME" || reason.trim() === ""}
              onClick={() => {
                void send(() => source.requestResume(reason, word));
                setWord("");
              }}
            >
              Resume
            </button>
          </div>
        </>
      )}
      {reply && (
        <p role="alert" className={reply.done ? "reply" : "reply not-done"}>
          {reply.message}
        </p>
      )}
    </Card>
  );
}
