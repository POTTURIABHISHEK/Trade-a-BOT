/*
display.tsx

WHAT IT DOES : Small shared parts: a card, a coloured label, a list of reasons, and how a time is written.
WHY NEEDED   : Every screen then looks and reads the same.
CHANGE IT    : when you want to change how these parts look or read.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only).
*/
import type { ReactNode } from "react";

export function Card({ title, tone, children }: { title?: string; tone?: "urgent" | "muted"; children: ReactNode }) {
  return (
    <section className={tone ? `card ${tone}` : "card"}>
      {title && <h2>{title}</h2>}
      {children}
    </section>
  );
}

/** The words carry the meaning; colour only helps. */
export function Badge({ kind, children }: { kind: "good" | "warn" | "bad" | "plain"; children: ReactNode }) {
  return <span className={`badge ${kind}`}>{children}</span>;
}

export function Reasons({ items }: { items: string[] }) {
  return (
    <ul>
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}

export function Field({ label, value }: { label: string; value: ReactNode }) {
  return (
    <div className="field">
      <dt>{label}</dt>
      <dd>{value}</dd>
    </div>
  );
}

/** Always India time, whatever the phone or PC is set to. */
export function indiaTime(iso: string): string {
  const when = new Date(iso);
  if (Number.isNaN(when.getTime())) return "time not known";
  return `${when.toLocaleString("en-IN", {
    timeZone: "Asia/Kolkata",
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
  })} IST`;
}
