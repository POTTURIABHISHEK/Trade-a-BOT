/*
SafetyPage.tsx

WHAT IT DOES : Shows the Stop switch and each money limit with where today stands.
WHY NEEDED   : You must see at once whether new trades are blocked, and why.
CHANGE IT    : when you want the safety screen to show something else.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8). The Stop switch is real; the limit figures are sample data.

Python works out every figure and whether it blocks. This screen only shows them.
*/
import { Card } from "../components/display";
import { StopPanel } from "../components/StopPanel";
import type { ScreenDataSource } from "../services/screenDataSource";
import type { Safety } from "../types/screenData";

export function SafetyPage({ safety, source }: { safety: Safety; source: ScreenDataSource }) {
  return (
    <>
      <h1>Safety</h1>
      <StopPanel safety={safety} source={source} />
      <Card title="Limits set for trading">
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Limit</th>
                <th>Allowed</th>
              </tr>
            </thead>
            <tbody>
              {safety.limits.map((line) => (
                <tr key={line.name}>
                  <td>{line.name}</td>
                  <td>{line.limit}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="note">
          From config/risk_limits.toml. How much of each limit is used today is shown once live trading is switched on;
          nothing trades now. Limits reduce risk. They cannot guarantee a maximum loss.
        </p>
      </Card>
    </>
  );
}
