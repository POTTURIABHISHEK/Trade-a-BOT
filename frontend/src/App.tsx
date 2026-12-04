/*
App.tsx

WHAT IT DOES : Asks for login, then lays out the screens: side menu, status bar, warnings and the screen viewed.
WHY NEEDED   : Nothing is shown before login, and the warnings that matter show on every screen.
CHANGE IT    : when you want to add a screen or change the menu.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : PARTLY BUILT (stage 8): password login, real Stop switch, System, Long term facts and paper trading,
               New IPO ratings, the owner's Money plan, six selectable looks (Look screen).
               Every screen shows real records only (owner, 2 Dec 2026): no sample figures.
               NOT built: authenticator login, HTTPS, live intraday suggestions and trades, Close All.
               Do not put these screens online.
*/
import { useCallback, useEffect, useMemo, useState } from "react";
import { Background } from "./components/Background";
import { indiaTime } from "./components/display";
import { Icon, type IconName } from "./components/Icon";
import { LookBackground } from "./components/LookBackground";
import { Logo } from "./components/Logo";
import { MotionToggle, useMotion } from "./components/MotionToggle";
import { AgentsPage } from "./pages/AgentsPage";
import { CapitalPage } from "./pages/CapitalPage";
import { HistoryPage } from "./pages/HistoryPage";
import { IpoPage } from "./pages/IpoPage";
import { LongTermPage } from "./pages/LongTermPage";
import { LooksPage } from "./pages/LooksPage";
import { LoginPage } from "./pages/LoginPage";
import { OpenTradesPage } from "./pages/OpenTradesPage";
import { SafetyPage } from "./pages/SafetyPage";
import { SectionPage } from "./pages/SectionPage";
import { SystemPage } from "./pages/SystemPage";
import { TodayPage } from "./pages/TodayPage";
import type { DashboardApi } from "./services/dashboardApi";
import { LOOK_NAMES, LOOKS, useLook, type LookName } from "./services/looks";
import { MARKET_SECTIONS, type SectionName } from "./services/marketSections";
import { screenSnapshot, stopSource } from "./services/screenDataSource";
import type { SystemStatus } from "./types/screenData";

const PAGES = {
  today: "Today",
  trades: "Open trades",
  safety: "Safety",
  capital: "Money plan",
  history: "History",
  intraday: "Intraday",
  fno: "F&O",
  shortterm: "Short term",
  longterm: "Long term",
  ipo: "New IPOs",
  system: "System",
  agents: "3D agents",
  looks: "Look",
} as const satisfies Partial<Record<IconName, string>>;
type PageName = keyof typeof PAGES;
export const REFRESH_MILLISECONDS = 5000;

const isSection = (name: PageName): name is PageName & SectionName => Object.hasOwn(MARKET_SECTIONS, name);

function pageFromAddress(): PageName {
  // "#ipo/<folder>" is the New IPOs screen with one IPO opened
  const name = window.location.hash.slice(1).split("/")[0] ?? "";
  return Object.hasOwn(PAGES, name) ? (name as PageName) : "today";
}

export function App({ api }: { api: DashboardApi }) {
  const [login, setLogin] = useState<"checking" | "out" | "in" | "unreachable">("checking");
  const [moving, toggleMotion] = useMotion();
  const [look, chooseLook] = useLook();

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
  if (login === "out") return <LoginPage api={api} moving={moving} look={look} onLoggedIn={() => setLogin("in")} />;
  return (
    <Screens api={api} moving={moving} toggleMotion={toggleMotion} look={look} chooseLook={chooseLook}
      onLoggedOut={() => setLogin("out")} />
  );
}

interface ScreensProps {
  api: DashboardApi;
  moving: boolean;
  toggleMotion: () => void;
  look: LookName;
  chooseLook: (next: LookName) => void;
  onLoggedOut: () => void;
}

function Screens({ api, moving, toggleMotion, look, chooseLook, onLoggedOut }: ScreensProps) {
  const [page, setPage] = useState<PageName>(pageFromAddress);
  const [clock, setClock] = useState(() => new Date().toISOString());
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
      setClock(new Date().toISOString());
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
  const safety = screenSnapshot(status).safety;
  const stopOn = safety.stopOn;

  useEffect(() => {
    const follow = () => setPage(pageFromAddress());
    window.addEventListener("hashchange", follow);
    follow(); // the address may have changed before the screen started listening
    return () => window.removeEventListener("hashchange", follow);
  }, []);

  return (
    <>
      {/* the chosen look's scenery; the 3D agents screen keeps its own 3D model */}
      {page === "agents" ? <Background moving={moving} quiet /> : <LookBackground look={look} moving={moving} />}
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
              </a>
            ))}
          </nav>
          <div className="side-buttons">
            <label className="look-switch">
              <span>Look</span>
              <select value={look} onChange={(e) => chooseLook(e.target.value as LookName)} aria-label="Look">
                {LOOK_NAMES.map((name) => (
                  <option key={name} value={name}>
                    {LOOKS[name].name}
                  </option>
                ))}
              </select>
            </label>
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
                <span className="status-chip">Now {indiaTime(clock)}</span>
              </div>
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
          </header>
          {/* the key replays the entrance movement when the page changes */}
          <main key={page}>
            {page === "today" && <TodayPage api={api} status={status} onLoggedOut={onLoggedOut} />}
            {page === "trades" && <OpenTradesPage api={api} onLoggedOut={onLoggedOut} />}
            {page === "safety" && <SafetyPage safety={safety} source={source} />}
            {page === "capital" && <CapitalPage api={api} onLoggedOut={onLoggedOut} />}
            {page === "history" && <HistoryPage api={api} status={status} onLoggedOut={onLoggedOut} />}
            {page === "system" && <SystemPage status={status} />}
            {page === "agents" && <AgentsPage moving={moving} />}
            {page === "looks" && <LooksPage look={look} choose={chooseLook} />}
            {page === "longterm" && <LongTermPage api={api} onLoggedOut={onLoggedOut} />}
            {page === "ipo" && <IpoPage api={api} onLoggedOut={onLoggedOut} />}
            {isSection(page) && page !== "longterm" && page !== "ipo" && <SectionPage name={page} />}
          </main>
        </div>
      </div>
    </>
  );
}
