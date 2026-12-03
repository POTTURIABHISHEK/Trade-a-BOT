/*
LooksPage.tsx

WHAT IT DOES : Lets you pick one of the six looks for the dashboard. Each card shows a picture of the look; the
               pick takes effect at once and is remembered on this PC.
WHY NEEDED   : The owner approved six selectable looks (docs/design/ui_preview.html) and asked to choose between them.
CHANGE IT    : when you want the picker to look different. The looks themselves: services/looks.ts, styles/looks.css.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT. Changes only the look; no data.
*/
import { Card } from "../components/display";
import { LookPicture } from "../components/LookBackground";
import { LOOK_NAMES, LOOKS, type LookName } from "../services/looks";

export function LooksPage({ look, choose }: { look: LookName; choose: (next: LookName) => void }) {
  return (
    <>
      <h1>Look</h1>
      <p className="note">
        Pick how the dashboard looks. It changes at once and is remembered on this PC. Only the look changes: the
        data, warnings and the Stop switch stay the same. With Motion off, the scenery stands still.
      </p>
      <div className="looks-grid">
        {LOOK_NAMES.map((name) => (
          <button
            key={name}
            type="button"
            className={`look-card${name === look ? " on" : ""}`}
            aria-pressed={name === look}
            onClick={() => choose(name)}
          >
            <LookPicture look={name} />
            <span className="look-name">{LOOKS[name].name}</span>
            <span className="look-mood">{LOOKS[name].mood}</span>
            <span className="look-design">{LOOKS[name].design}</span>
            <span className="look-use">{name === look ? "In use" : "Use this look"}</span>
          </button>
        ))}
      </div>
      <Card title="Good to know">
        <p className="note">
          Crystal Light is the only light look; the other five are dark. The 3D agents screen keeps its own 3D model.
        </p>
      </Card>
    </>
  );
}
