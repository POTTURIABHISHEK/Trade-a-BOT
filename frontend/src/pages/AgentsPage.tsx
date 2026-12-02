/*
AgentsPage.tsx

WHAT IT DOES : Shows the 3D system view, the list of agents, and the chosen one's job and how much is built.
WHY NEEDED   : You can see how the whole tool is meant to work, and what is still missing.
CHANGE IT    : when you want this page to show something else.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only). An illustration of the design, with no live activity.

The 3D part is loaded only when this page is opened.
*/
import { lazy, Suspense, useState } from "react";
import { Badge, Card } from "../components/display";
import { SafePicture } from "../components/SafePicture";
import { AGENTS, MASTER, STATE_WORDS } from "../services/agentInfo";

const AgentScene = lazy(() => import("../components/AgentScene"));
const KIND = { built: "good", partly: "warn", not_built: "plain" } as const;

export function AgentsPage({ moving }: { moving: boolean }) {
  const [chosen, setChosen] = useState(MASTER.id);
  const all = [MASTER, ...AGENTS];
  const agent = all.find((a) => a.id === chosen) ?? MASTER;
  return (
    <>
      <h1>System architecture</h1>
      <p className="warnings">
        <strong>Picture of the design only.</strong> The movement does not mean any agent is working now.
      </p>
      <div className="architecture">
        <div className="stage">
          <SafePicture>
            <Suspense fallback={<p className="note loading">Loading the 3D picture...</p>}>
              <AgentScene chosen={chosen} moving={moving} onChoose={setChosen} />
            </Suspense>
          </SafePicture>
          <p className="stage-help">Drag to turn. Select a module.</p>
        </div>
        <div className="agent-side">
          <div className="agent-list">
            {all.map((a, i) => (
              <button
                key={a.id}
                type="button"
                className={`agent-row ${a.state}`}
                aria-pressed={a.id === chosen}
                aria-label={a.name}
                onClick={() => setChosen(a.id)}
              >
                <span className="agent-number">{i === 0 ? "00" : `0${i}`}</span>
                <span>{a.name}</span>
                <i title={STATE_WORDS[a.state]} />
              </button>
            ))}
          </div>
          <div key={agent.id} className="agent-detail">
            <Card title={agent.name}>
              <p>
                <Badge kind={KIND[agent.state]}>{STATE_WORDS[agent.state]}</Badge>
              </p>
              <p>
                <strong>Job.</strong> {agent.job}
              </p>
              <p>
                <strong>Today.</strong> {agent.today}
              </p>
            </Card>
          </div>
        </div>
      </div>
      <p className="note">
        Light pulses follow the order information is meant to travel. A dashed module is not built.
      </p>
    </>
  );
}
