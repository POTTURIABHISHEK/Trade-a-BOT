/*
Logo.tsx

WHAT IT DOES : Draws the ABHI AI Trader mark: a dark tile with an "A" whose crossbar is a rising line.
WHY NEEDED   : One logo, drawn in code, so it stays sharp at every size.
CHANGE IT    : when you want a different logo. Change public/favicon.svg (the browser tab picture) too.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only). It draws itself once; the movement is set in styles/motion.css.
*/
import { useId } from "react";

export function Logo({ size = 40 }: { size?: number }) {
  const id = useId();
  return (
    <svg className="logo" width={size} height={size} viewBox="0 0 64 64" role="img" aria-label="ABHI AI Trader logo">
      <defs>
        <linearGradient id={`${id}-line`} x1="0" y1="1" x2="1" y2="0">
          <stop offset="0" stopColor="#3b82f6" />
          <stop offset="1" stopColor="#5eead4" />
        </linearGradient>
        <linearGradient id={`${id}-tile`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#172033" />
          <stop offset="1" stopColor="#0a0f1a" />
        </linearGradient>
      </defs>
      <rect x="1" y="1" width="62" height="62" rx="15" fill={`url(#${id}-tile)`} stroke="#2a3852" strokeWidth="1.5" />
      <path
        d="M16 48 32 15l16 33"
        fill="none"
        stroke="#e8eefc"
        strokeWidth="4"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path
        className="logo-line"
        d="M12 43l14-9 8 5 18-17"
        fill="none"
        stroke={`url(#${id}-line)`}
        strokeWidth="3.5"
        strokeLinecap="round"
        strokeLinejoin="round"
        pathLength={1}
      />
    </svg>
  );
}
