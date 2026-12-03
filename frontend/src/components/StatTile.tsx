/*
StatTile.tsx

WHAT IT DOES : Shows one key fact as a panel you can click through to its screen.
WHY NEEDED   : The most important facts can be read at a glance. Every tile shows real data (owner, 2 Dec 2026).
CHANGE IT    : when you want the overview panels to look or behave differently.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only).

It only shows what it is given. It never counts up or animates a number, so no wrong value is ever on screen.
*/
import type { PointerEvent, ReactNode } from "react";

const MOST_DEGREES = 7;

export function leanToward(event: PointerEvent<HTMLElement>) {
  if (document.documentElement.dataset["motion"] === "off" || event.pointerType !== "mouse") return;
  const box = event.currentTarget.getBoundingClientRect();
  const across = (event.clientX - box.left) / box.width - 0.5;
  const down = (event.clientY - box.top) / box.height - 0.5;
  event.currentTarget.style.setProperty("--tilt-x", `${(-down * MOST_DEGREES).toFixed(2)}deg`);
  event.currentTarget.style.setProperty("--tilt-y", `${(across * MOST_DEGREES).toFixed(2)}deg`);
  event.currentTarget.style.setProperty("--light-x", `${((across + 0.5) * 100).toFixed(1)}%`);
  event.currentTarget.style.setProperty("--light-y", `${((down + 0.5) * 100).toFixed(1)}%`);
}

export function leanBack(event: PointerEvent<HTMLElement>) {
  event.currentTarget.style.removeProperty("--tilt-x");
  event.currentTarget.style.removeProperty("--tilt-y");
}

interface Props {
  label: string;
  value: ReactNode;
  tone?: "good" | "warn" | "bad";
  href: string;
}

export function StatTile({ label, value, tone, href }: Props) {
  return (
    <a className={`tile ${tone ?? ""}`} href={href}>
      <span className="tile-label">{label}</span>
      <span className="tile-value">{value}</span>
    </a>
  );
}
