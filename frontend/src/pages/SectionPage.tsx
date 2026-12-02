/*
SectionPage.tsx

WHAT IT DOES : Shows one market section: its true state, what exists, what it will show and what it still needs.
WHY NEEDED   : You can see all five sections and tell what works and what does not.
CHANGE IT    : when you want these screens to look different. The words are in services/marketSections.ts.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (screens only). No market data is shown and no suggestion can be given.
*/
import { Badge, Card, Reasons } from "../components/display";
import { AS_OF, MARKET_SECTIONS, type MarketSection, type SectionName } from "../services/marketSections";

export function SectionPage({ name }: { name: SectionName }) {
  const section: MarketSection = MARKET_SECTIONS[name];
  return (
    <>
      <h1>{section.title}</h1>
      <p className="note">{section.covers}</p>
      <Card>
        <p>
          <Badge kind={section.state === "Not built" ? "bad" : "warn"}>{section.state}</Badge>{" "}
          <Badge kind="plain">No suggestions</Badge>
        </p>
        <p className="note">Plan status as written on {AS_OF}. This page is not live and shows no market figures.</p>
      </Card>
      <Card title="What exists today">
        <Reasons items={[...section.today]} />
      </Card>
      <Card title="What this screen will show first (planned)">
        <Reasons items={[...section.willShow]} />
      </Card>
      <Card title="Still needed">
        <Reasons items={[...section.stillNeeded]} />
      </Card>
    </>
  );
}
