/*
TodayPage.tsx

WHAT IT DOES : Shows today's suggestions, or "No trade" with the reasons.
WHY NEEDED   : This is the main screen: what, if anything, to do now.
CHANGE IT    : when you want the main screen to show something else.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only), shows sample data.
*/
import { Card, Reasons } from "../components/display";
import { SuggestionCard } from "../components/SuggestionCard";
import type { Decision } from "../types/screenData";

export function TodayPage({ decision, now }: { decision: Decision; now: string }) {
  return (
    <>
      <h1>Today</h1>
      {decision.suggestions.length === 0 ? (
        <Card title="No trade">
          <p>Keeping cash is a valid decision.</p>
          {decision.noTradeReasons.length > 0 ? (
            <Reasons items={decision.noTradeReasons} />
          ) : (
            <p>No stock passed every check.</p>
          )}
        </Card>
      ) : (
        decision.suggestions.map((s) => <SuggestionCard key={`${s.symbol}-${s.madeAt}`} suggestion={s} now={now} />)
      )}
      {decision.rejected.length > 0 && (
        <Card title="Looked at and rejected">
          {decision.rejected.map((item) => (
            <div key={item.symbol}>
              <h3>{item.symbol}</h3>
              <Reasons items={item.reasons} />
            </div>
          ))}
        </Card>
      )}
    </>
  );
}
