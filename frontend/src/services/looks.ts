/*
looks.ts

WHAT IT DOES : The six looks you can pick for the dashboard, and remembers your pick on this PC.
WHY NEEDED   : The owner approved six selectable looks in docs/design/ui_preview.html (30 Nov 2026) and asked for
               them in the real dashboard (2 Dec 2026).
CHANGE IT    : when you want to add, rename or reorder a look. Colours and shapes: styles/looks.css.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT. Only changes how the screens look; no data, no suggestion.
*/
import { useEffect, useState } from "react";

export const LOOKS = {
  horizon: { name: "Ridge Horizon", mood: "Fly over mountain ridges toward a low sun.", design: "Square slabs, solid gold block keys" },
  city: { name: "Neon City", mood: "Drive between lit 3D towers.", design: "Cockpit frames, cut-corner keys" },
  tunnel: { name: "Warp Tunnel", mood: "Fly through a turning tunnel.", design: "Slanted panels, arrow-ended keys" },
  globe: { name: "World Orbit", mood: "A turning globe with orbiting light.", design: "Rounded glass, glossy capsule keys" },
  crystal: { name: "Crystal Light", mood: "Light look: glass crystals floating.", design: "Frosted white panels, soft keys" },
  grid: { name: "Retro Grid", mood: "Neon grid, wire mountains, striped sun.", design: "Thick outlines, arcade keys" },
} as const;
export type LookName = keyof typeof LOOKS;
export const LOOK_NAMES = Object.keys(LOOKS) as LookName[];
const KEY = "abhi-look";
const isLook = (x: unknown): x is LookName => typeof x === "string" && Object.hasOwn(LOOKS, x);

function savedLook(): LookName {
  try {
    const saved = window.localStorage.getItem(KEY);
    if (isLook(saved)) return saved;
  } catch {
    // storage may be blocked: start with the first look
  }
  return "horizon";
}

/** The chosen look, set on <html data-theme> so styles/looks.css can dress every screen. */
export function useLook(): [LookName, (next: LookName) => void] {
  const [look, setLook] = useState<LookName>(savedLook);
  useEffect(() => {
    document.documentElement.dataset["theme"] = look;
  }, [look]);
  const choose = (next: LookName) => {
    if (!isLook(next)) return;
    try {
      window.localStorage.setItem(KEY, next);
    } catch {
      // not remembered, the look still changes now
    }
    setLook(next);
  };
  return [look, choose];
}
