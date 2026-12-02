/*
SuggestionCard.tsx

WHAT IT DOES : Shows one trade suggestion with everything needed to judge it.
WHY NEEDED   : You place the trade yourself, so every number and the expiry must be clear.
CHANGE IT    : when you want a suggestion to show something else.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only).

An expired suggestion, or one whose time cannot be read, is marked "do not use".
*/
import type { Suggestion } from "../types/screenData";
import { Badge, Card, Field, indiaTime, Reasons } from "./display";

export function isExpired(expiresAt: string, now: string): boolean {
  const end = Date.parse(expiresAt);
  const current = Date.parse(now);
  return !(current < end); // an unreadable time counts as expired
}

export function SuggestionCard({ suggestion: s, now }: { suggestion: Suggestion; now: string }) {
  const expired = isExpired(s.expiresAt, now);
  return (
    <Card tone={expired ? "muted" : undefined}>
      <div className="card-head">
        <h3>{s.symbol}</h3>
        <Badge kind="plain">{s.direction === "buy" ? "BUY" : "SHORT (sell first)"}</Badge>
        <Badge kind={s.confidence === "high" || s.confidence === "medium" ? "good" : "bad"}>
          {s.confidence} confidence, {s.similarTrades} similar past trades
        </Badge>
        {expired && <Badge kind="bad">EXPIRED: do not use</Badge>}
      </div>
      <dl className="fields">
        <Field label="Quantity" value={s.quantity} />
        <Field label="Entry price limit" value={s.entryLimit} />
        <Field label="Stop-loss" value={s.stop} />
        <Field label="Target" value={s.target ?? "No fixed target"} />
        <Field label="Estimated loss at stop, with costs" value={`Rs ${s.lossAtStop}`} />
        <Field label="Valid until" value={indiaTime(s.expiresAt)} />
      </dl>
      <p>
        <strong>Exit:</strong> {s.exitRule}
      </p>
      <p>
        <strong>
          Why ({s.rule}, version {s.ruleVersion}):
        </strong>
      </p>
      <Reasons items={s.conditionsPassed} />
      <p className="note">A real loss can be larger than the estimate if the price jumps or an order does not fill.</p>
    </Card>
  );
}
