/*
Icon.tsx

WHAT IT DOES : Draws the small line icons used in the menu and panels.
WHY NEEDED   : One matching set of icons, drawn in code, with no downloads from other sites.
CHANGE IT    : when you add a screen or want another icon.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only).

Icons are decoration: the words beside them carry the meaning.
*/
const PATHS = {
  today: "M3 17l5-5 4 3 8-9M15 6h5v5",
  trades: "M4 7h13l-3-3M20 17H7l3 3",
  safety: "M12 3l8 3v6c0 5-3.4 8-8 9-4.6-1-8-4-8-9V6zM9 12l2 2 4-4",
  history: "M3 12a9 9 0 1 0 3-6.7L3 8M3 3v5h5M12 7v5l4 2",
  system: "M4 5h16v6H4zM4 13h16v6H4zM8 8h.01M8 16h.01",
  agents: "M12 2l8.5 5v10L12 22l-8.5-5V7zM12 12l8.5-5M12 12L3.500 7M12 12v10",
  intraday: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7v5l3 3",
  fno: "M4 4v16h16M7 15h4l6-9M11 15l6 3",
  shortterm: "M5 5h14v15H5zM5 9h14M9 3v4M15 3v4",
  longterm: "M4 20h16M6 20v-5M11 20v-9M16 20V6",
  ipo: "M12 3l2.7 5.6 6.1.8-4.5 4.2 1.1 6-5.4-3-5.4 3 1.1-6-4.5-4.2 6.1-.8z",
  capital: "M3 7h16a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2zM3 7l3-3h11M16 13.5h2",
  logout: "M10 4H5v16h5M15 8l4 4-4 4M19 12H9",
  motion: "M3 8h11a3 3 0 1 0-3-3M3 12h15a3 3 0 1 1-3 3M3 16h8",
  lock: "M6 11h12v9H6zM9 11V8a3 3 0 0 1 6 0v3",
  alert: "M12 4l9 16H3zM12 10v4M12 17h.01",
  looks: "M12 3a9 9 0 1 0 0 18c1.1 0 1.5-.8 1.5-1.5 0-1-1-1.3-1-2.3 0-.8.7-1.2 1.5-1.2H16a5 5 0 0 0 5-5c0-4.4-4-8-9-8zM7.5 11h.01M10 7.5h.01M14.5 7.5h.01",
} as const;

export type IconName = keyof typeof PATHS;

export function Icon({ name, size = 18 }: { name: IconName; size?: number }) {
  return (
    <svg
      className="icon"
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d={PATHS[name]} />
    </svg>
  );
}
