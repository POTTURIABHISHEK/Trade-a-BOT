/*
MotionToggle.tsx

WHAT IT DOES : Switches all movement on or off, and remembers the choice on this device.
WHY NEEDED   : Movement must never be forced on you, for comfort or on a slow device.
CHANGE IT    : when you want to change how movement is switched.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only).

It starts off when the device asks for reduced movement.
*/
import { useEffect, useState } from "react";
import { Icon } from "./Icon";

const NAME = "abhi-motion";

function startingChoice(): boolean {
  try {
    const saved = window.localStorage.getItem(NAME);
    if (saved === "on" || saved === "off") return saved === "on";
  } catch {
    // storage may be blocked: use the device's setting
  }
  return !window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
}

export function useMotion(): [boolean, () => void] {
  const [moving, setMoving] = useState(startingChoice);
  useEffect(() => {
    document.documentElement.dataset["motion"] = moving ? "on" : "off";
  }, [moving]);
  const toggle = () => {
    try {
      window.localStorage.setItem(NAME, moving ? "off" : "on");
    } catch {
      // not remembered, nothing else changes
    }
    setMoving(!moving);
  };
  return [moving, toggle];
}

export function MotionToggle({ moving, toggle }: { moving: boolean; toggle: () => void }) {
  return (
    <button type="button" className="quiet-button" aria-pressed={moving} onClick={toggle}>
      <Icon name="motion" size={16} />
      <span>Motion: {moving ? "on" : "off"}</span>
    </button>
  );
}
