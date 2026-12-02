/*
App.tsx

WHAT IT DOES : Asks for login, then lays out the screens: side menu, status bar, warnings and the screen viewed.
WHY NEEDED   : Nothing is shown before login, and the warnings that matter show on every screen.
CHANGE IT    : when you want to add a screen or change the menu.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : PARTLY BUILT (stage 8): password login, real Stop switch, System screen and Long term facts; the other screens
               show sample data. NOT built: authenticator login, HTTPS, real suggestions and trades, Close All.
               Do not put these screens online.
*/
import { useCallback, useEffect, useMemo, useState } from "react";
import { Background } from "./components/Background";
import { indiaTime } from "./components/display";
import { Icon, type IconName } from "./components/Icon";
import { Logo } from "./components/Logo";
import { MotionToggle, useMotion } from "./components/MotionToggle";
import { StatTile } from "./components/StatTile";
import { AgentsPage } from "./pages/AgentsPage";
import { HistoryPage } from "./pages/HistoryPage";
import { IpoPage } from "./pages/IpoPage";
import { LongTermPage } from "./pages/LongTermPage";
import { LoginPage } from "./pages/LoginPage";
import { OpenTradesPage } from "./pages/OpenTradesPage";
import { SafetyPage } from "./pages/SafetyPage";
import { SectionPage } from "./pages/SectionPage";
import { SystemPage } from "./pages/SystemPage";
import { TodayPage } from "./pages/TodayPage";
import type { DashboardApi } from "./services/dashboardApi";
import { MARKET_SECTIONS, type SectionName } from "./services/marketSections";
import { SCENARIOS, type Scenario } from "./services/sampleData";
import { screenSnapshot, stopSource } from "./services/screenDataSource";
import type { Snapshot, SystemStatus } from "./types/screenData";

const PAGES = {
  today: "Today",
  trades: "Open trades",
  safety: "Safety",
  history: "History",
  intraday: "Intraday",
  fno: "F&O",
  shortterm: "Short term",
  longterm: "Long term",
  ipo: "New IPOs",
  system: "System",
  agents: "3D agents",
} as const satisfies Partial<Record<IconName, string>>;
type PageName = keyof typeof PAGES;
export const REFRESH_MILLISECONDS = 5000;

const isSection = (name: PageName): name is PageName & SectionName => Object.hasOwn(MARKET_SECTIONS, name);

function pageFromAddress(): PageName {
  const name = window.location.hash.slice(1);
  return Object.hasOwn(PAGES, name) ? (name as PageName) : "today";
}

export function App({ api }: { api: DashboardApi }) {
  const [login, setLogin] = useState<"checking" | "out" | "in" | "unreachable">("checking");
  const [moving, toggleMotion] = useMotion();

  const check = useCallback(async () => {
    const answer = await api.isLoggedIn();
    setLogin(answer === null ? "unreachable" : answer ? "in" : "out");
  }, [api]);
  useEffect(() => void check(), [check]);

  if (login === "checking") return <p className="centre note">Starting...</p>;
  if (login === "unreachable")
    return (
      <div className="centre">
        <Logo size={64} />
        <p role="alert" className="reply not-done">
          The tool is not answering. Start it with Open Dashboard, and keep its black window open.
        </p>
        <button type="button" onClick={() => void check()}>
          Try again
        </button>
      </div>
    );
  if (login === "out") return <LoginPage api={api} moving={moving} onLoggedIn={() => setLogin("in")} />;
  return <Screens api={api} moving={moving} toggleMotion={toggleMotion} onLoggedOut={() => setLogin("out")} />;
}

interface ScreensProps {
  api: DashboardApi;
  moving: boolean;
  toggleMotion: () => void;
  onLoggedOut: () => void;
}

function Screens({ api, moving, toggleMotion, onLoggedOut }: ScreensProps) {
  const [page, setPage] = useState<PageName>(pageFromAddress);
  const [scenario, setScenario] = useState<Scenario>("normal");
  // null until Python answers, and again whenever it stops answering
  const [status, setStatus] = useState<SystemStatus | null>(null);
  const [asked, setAsked] = useState(false);
  const [logoutProblem, setLogoutProblem] = useState(false);
  const [outdated, setOutdated] = useState(false);

  const refresh = useCallback(async () => {
    const [answer, old] = await Promise.all([api.status(), api.isOutdated()]);
    if (answer === "logged_out") onLoggedOut();
    else {
      setStatus(answer);
      setOutdated(old);
      setAsked(true);
    }
  }, [api, onLoggedOut]);
  useEffect(() => {
    void refresh();
    const timer = window.setInterval(() => void refresh(), REFRESH_MILLISECONDS);
    return () => window.clearInterval(timer);
    // onLoggedOut is a new function each time; the timer must not restart for that
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [api]);

  const source = useMemo(() => stopSource(api, () => void refresh()), [api, refresh]);
  const data = screenSnapshot(scenario, status);
  const urgent = data.openTrades.filter((t) => t.action !== "hold").length;
  const stopOn = data.safety.stopOn;

  useEffect(() => {
    const follow = () => setPage(pageFromAddress());
    window.addEventListener("hashchange", follow);
    follow(); // the address may have changed before the screen started listening
    return () => window.removeEventListener("hashchange", follow);
  }, []);

  return (
    <>
      <Background moving={moving && page !== "agents"} quiet />
      <div className="shell">
        <aside className="sidebar">
          <div className="brand">
            <Logo size={38} />
            <span>
              <span className="app-name">ABHI AI Trader</span>
              <span className="app-sub">Private desk</span>
            </span>
          </div>
          <nav aria-label="Screens">
            {(Object.keys(PAGES) as PageName[]).map((name) => (
              <a key={name} href={`#${name}`} aria-current={page === name ? "page" : undefined}>
                <Icon name={name} />
                <span>{PAGES[name]}</span>
                {name === "trades" && urgent > 0 && (
                  <span className="count">
                    {urgent}
                    <span className="read-only-aloud"> urgent</span>
                  </span>
                )}
              </a>
            ))}
          </nav>
          <div className="side-buttons">
            <MotionToggle moving={moving} toggle={toggleMotion} />
            <button
              type="button"
              className="quiet-button"
              onClick={async () => {
                if (await api.logOut()) onLoggedOut();
                else setLogoutProblem(true);
              }}
            >
              <Icon name="logout" size={16} />
              <span>Log out</span>
            </button>
          </div>
        </aside>

        <div className="content">
          <header>
            <div className="topbar">
              <div className="chips-row">
                <span className={`status-chip ${stopOn === false ? "good" : "bad"}`}>
                  <i aria-hidden="true" />
                  {stopOn === false ? "New trades not stopped" : stopOn ? "Stop on" : "Stop state not known"}
                </span>
                <span className="status-chip">Sample time {indiaTime(data.asOf)}</span>
              </div>
              <label className="example-picker">
                <span>Example</span>
                <select value={scenario} onChange={(e) => setScenario(e.target.value as Scenario)}>
                  {Object.entries(SCENARIOS).map(([key, text]) => (
                    <option key={key} value={key}>
                      {text}
                    </option>
                  ))}
                </select>
              </label>
            </div>
            <div className="sample-banner" role="note">
              <Icon name="alert" size={16} />
              <span>
                <strong>SAMPLE DATA: made up trades and figures.</strong> Not advice. Only the Stop switch, System, the
                strategy tests on History, Long term facts and New IPO ratings are real.
              </span>
            </div>
            {logoutProblem && <p className="alert-strip">NOT logged out: the tool did not answer.</p>}
            {outdated && (
              <p className="alert-strip" role="alert">
                OLD VERSION RUNNING: the tool was changed after it started. Close its black window and start Open
                Dashboard again, or some screens will fail.
              </p>
            )}
            {asked && status === null && (
              <p className="alert-strip">The tool is not answering: nothing real on these screens can be trusted.</p>
            )}
            {asked && stopOn !== false && <p className="alert-strip">Stop is on or cannot be read: no new trades.</p>}
            {urgent > 0 && (
              <p className="alert-strip">
                <a href="#trades">{urgent} sample open trade(s) need you now. See Open trades.</a>
              </p>
            )}
          </header>
          {/* the key replays the entrance movement and clears typed text when the page or example changes */}
          <main key={`${page}-${scenario}`}>
            {/* sample data uses its own fixed time; live data must use a ticking clock */}
            {page === "today" && (
              <>
                <Overview data={data} urgent={urgent} />
                <TodayPage decision={data.decision} now={data.asOf} />
              </>
            )}
            {page === "trades" && <OpenTradesPage trades={data.openTrades} />}
            {page === "safety" && <SafetyPage safety={data.safety} source={source} />}
            {page === "history" && <HistoryPage decisions={data.history} status={status} />}
            {page === "system" && <SystemPage status={status} />}
            {page === "agents" && <AgentsPage moving={moving} />}
            {page === "longterm" && <LongTermPage api={api} onLoggedOut={onLoggedOut} />}
            {page === "ipo" && <IpoPage api={api} onLoggedOut={onLoggedOut} />}
            {isSection(page) && page !== "longterm" && page !== "ipo" && <SectionPage name={page} />}
          </main>
        </div>
      </div>
    </>
  );
}

function Overview({ data, urgent }: { data: Snapshot; urgent: number }) {
  const stopOn = data.safety.stopOn;
  return (
    <div className="tiles">
      <StatTile
        label="Stop switch"
        value={stopOn === false ? "Off" : stopOn ? "On" : "Not known"}
        tone={stopOn === false ? "good" : "bad"}
        real
        href="#safety"
      />
      <StatTile label="Suggestions" value={data.decision.suggestions.length} href="#today" />
      <StatTile label="Open trades" value={data.openTrades.length} href="#trades" />
      <StatTile label="Need you now" value={urgent} tone={urgent > 0 ? "bad" : undefined} href="#trades" />
    </div>
  );
}
