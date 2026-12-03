/*
LookBackground.tsx

WHAT IT DOES : Paints the chosen look's moving scenery behind the screens (components/lookScenes.ts).
WHY NEEDED   : Part of the six approved looks. Built to stay smooth: drawn at a lower resolution, about 24 times a
               second, stopped while the window is hidden, and drawn once (still) when Motion is off. No blur is
               laid over it, which was the cause of the old lag.
CHANGE IT    : when you want the scenery faster, slower, sharper or softer.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT. Scenery only: no data.
*/
import { useEffect, useRef } from "react";
import type { LookName } from "../services/looks";
import { SCENES } from "./lookScenes";

const SHARPNESS = 0.6; // share of the screen's pixels drawn; the scenery is soft, so this costs nothing to the eye
const FRAME_GAP = 1000 / 24;

export function LookBackground({ look, moving }: { look: LookName; moving: boolean }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const cv = canvas.current;
    const g = cv?.getContext("2d");
    if (!cv || !g) return; // no canvas (tests, very old browser): the plain colour behind stays
    const scene = SCENES[look];
    let t = 14, mx = 0, my = 0, tx = 0, ty = 0, last = performance.now(), frame = 0;
    const size = () => {
      cv.width = Math.max(1, Math.round(window.innerWidth * SHARPNESS));
      cv.height = Math.max(1, Math.round(window.innerHeight * SHARPNESS));
    };
    const paint = () => scene(g, cv.width, cv.height, t, mx, my);
    const loop = (now: number) => {
      if (now - last >= FRAME_GAP) {
        const step = Math.min(now - last, 120) / 1000;
        t += step;
        last = now;
        mx += (tx - mx) * Math.min(1, step * 3);
        my += (ty - my) * Math.min(1, step * 3);
        paint();
      }
      frame = requestAnimationFrame(loop);
    };
    const start = () => {
      cancelAnimationFrame(frame);
      if (moving && !document.hidden) {
        last = performance.now();
        frame = requestAnimationFrame(loop);
      }
    };
    const follow = (e: PointerEvent) => {
      if (e.pointerType === "touch") return;
      tx = e.clientX / window.innerWidth - 0.5;
      ty = e.clientY / window.innerHeight - 0.5;
    };
    const resize = () => {
      size();
      paint();
    };
    size();
    paint();
    start();
    window.addEventListener("resize", resize);
    if (moving) window.addEventListener("pointermove", follow, { passive: true });
    document.addEventListener("visibilitychange", start);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("resize", resize);
      window.removeEventListener("pointermove", follow);
      document.removeEventListener("visibilitychange", start);
    };
  }, [look, moving]);
  return (
    <div className="background look-scene" aria-hidden="true">
      <canvas ref={canvas} />
      <div className="look-shade" />
    </div>
  );
}

/** A small still picture of a look, for the look picker. Drawn once, so the picker costs nothing. */
export function LookPicture({ look }: { look: LookName }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const g = canvas.current?.getContext("2d");
    if (g && canvas.current) SCENES[look](g, canvas.current.width, canvas.current.height, 14, 0, 0);
  }, [look]);
  return <canvas ref={canvas} width={480} height={240} className="look-picture" aria-hidden="true" />;
}
