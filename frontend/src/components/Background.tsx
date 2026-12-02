/*
Background.tsx

WHAT IT DOES : Puts the dark background and its 3D surface behind a screen.
WHY NEEDED   : The 3D part loads after the screen, so it never delays the words and warnings.
CHANGE IT    : when you want the background to be stronger or weaker.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only). Decoration only.
*/
import { lazy, Suspense } from "react";
import { SafePicture } from "./SafePicture";

const Backdrop = lazy(() => import("./Backdrop"));

export function Background({ moving, quiet }: { moving: boolean; quiet?: boolean }) {
  return (
    <div className={quiet ? "background quiet" : "background"} aria-hidden="true">
      <SafePicture fallback={null}>
        <Suspense fallback={null}>
          <Backdrop moving={moving} />
        </Suspense>
      </SafePicture>
    </div>
  );
}
