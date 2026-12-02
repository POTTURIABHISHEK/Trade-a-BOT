/*
OpenTradesPage.tsx

WHAT IT DOES : Shows every open trade, its stop and target, what the tool advises, and warnings.
WHY NEEDED   : An urgent trade must be impossible to miss.
CHANGE IT    : when you want open trades to show something else.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only), shows sample data.

The order is the one Python sends (urgent first). "Unknown" is treated as urgent, never as all right.
*/
import { Badge, Card, Field, indiaTime, Reasons } from "../components/display";
import type { OpenTrade } from "../types/screenData";

const ADVICE = {
  exit: { kind: "bad", text: "CLOSE THIS TRADE" },
  unknown: { kind: "bad", text: "CANNOT CHECK: look at your broker" },
  hold: { kind: "plain", text: "No exit rule met" },
} as const;

export function OpenTradesPage({ trades }: { trades: OpenTrade[] }) {
  return (
    <>
      <h1>Open trades</h1>
      {trades.length === 0 && (
        <Card>
          <p>No open trades in these records. Your broker's app shows what you really hold.</p>
        </Card>
      )}
      {trades.map((trade) => (
        <Card key={trade.symbol} tone={trade.action === "hold" ? undefined : "urgent"}>
          <div className="card-head">
            <h3>{trade.symbol}</h3>
            <Badge kind="plain">{trade.direction === "buy" ? "BOUGHT" : "SHORT"}</Badge>
            <Badge kind={ADVICE[trade.action].kind}>{ADVICE[trade.action].text}</Badge>
          </div>
          <p>{trade.reason}</p>
          <dl className="fields">
            <Field label="Quantity" value={trade.quantity} />
            <Field label="Entry price" value={trade.entryPrice} />
            <Field label="Stop-loss" value={trade.stop} />
            <Field label="Target" value={trade.target ?? "No fixed target"} />
            <Field label="Last price" value={trade.lastPrice ?? "NOT KNOWN"} />
            <Field label="Price time" value={trade.lastPriceAt ? indiaTime(trade.lastPriceAt) : "NOT KNOWN"} />
          </dl>
          {trade.warnings.length > 0 && (
            <div className="warnings">
              <strong>Warnings</strong>
              <Reasons items={trade.warnings} />
            </div>
          )}
        </Card>
      ))}
      <p className="note">
        You place and manage every order at your broker. A stop shown here is not proof that a stop order exists
        there.
      </p>
    </>
  );
}
