/*
LoginPage.tsx

WHAT IT DOES : Asks for the password before any screen is shown.
WHY NEEDED   : Only you may use the dashboard and its Stop switch.
CHANGE IT    : when the login steps change, such as adding the authenticator code.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8): password only. Python checks it; the password is not in these files.

The words beside the login box say only what is true of the tool today.
*/
import { useState, type FormEvent } from "react";
import { LookBackground } from "../components/LookBackground";
import type { LookName } from "../services/looks";
import { Icon } from "../components/Icon";
import { Logo } from "../components/Logo";
import { leanBack, leanToward } from "../components/StatTile";
import type { DashboardApi } from "../services/dashboardApi";

export function LoginPage({ api, moving, onLoggedIn, look = "horizon" }: { api: DashboardApi; moving: boolean; onLoggedIn: () => void; look?: LookName }) {
  const [password, setPassword] = useState("");
  const [shown, setShown] = useState(false);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<{ text: string; count: number } | null>(null);

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    if (password === "") {
      // not sent to Python, so it is not counted as a wrong try
      setProblem((old) => ({ text: "Type your password first.", count: (old?.count ?? 0) + 1 }));
      return;
    }
    setBusy(true);
    const result = await api.logIn(password);
    setBusy(false);
    setPassword("");
    if (result.done) onLoggedIn();
    else setProblem((old) => ({ text: result.message, count: (old?.count ?? 0) + 1 }));
  };

  return (
    <>
      <LookBackground look={look} moving={moving} />
      <div className="login-page">
        <section className="login-intro">
          <Logo size={64} />
          <p className="eyebrow">Private trading desk</p>
          <h2>ABHI AI Trader</h2>
          <p>News, market data and technical analysis, checked by fixed rules before anything is suggested.</p>
          <ul>
            <li>Code and fixed rules decide</li>
            <li>No clear rule means no trade</li>
            <li>In development: it places no orders</li>
          </ul>
        </section>
        {/* the key restarts the refusal movement each time the password is refused */}
        <form
          key={problem?.count ?? 0}
          className={problem ? "login-box refused" : "login-box"}
          onSubmit={submit}
          onPointerMove={leanToward}
          onPointerLeave={leanBack}
        >
          <span className="lock">
            <Icon name="lock" size={20} />
          </span>
          <h1>Sign in</h1>
          <p className="note">Enter your dashboard password.</p>
          <label>
            Password
            <input
              type={shown ? "text" : "password"}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
              maxLength={200}
              autoFocus
            />
          </label>
          <label className="inline">
            <input type="checkbox" checked={shown} onChange={(e) => setShown(e.target.checked)} />
            Show password
          </label>
          <button type="submit" className="primary" disabled={busy}>
            {busy ? "Checking..." : "Log in"}
          </button>
          {problem && (
            <p role="alert" className="reply not-done">
              {problem.text}
            </p>
          )}
          <p className="note small-print">This PC only. Five wrong tries lock sign-in for one minute.</p>
        </form>
      </div>
    </>
  );
}
