/*
screenDataSource.ts

WHAT IT DOES : The one place the screens get their data from, and send Stop and resume.
WHY NEEDED   : Connecting more real data later then changes this file, not every screen.
CHANGE IT    : when Python can send real suggestions and trades.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : PARTLY BUILT (stage 8): suggestions, trades, limits and history are sample data. The Stop switch
               is the real one, from Python.
*/
import type { Snapshot, SystemStatus } from "../types/screenData";
import type { DashboardApi, RequestResult } from "./dashboardApi";
import { sampleSnapshot, type Scenario } from "./sampleData";

export interface ScreenDataSource {
  requestStop(reason: string): Promise<RequestResult>;
  requestResume(reason: string, confirmWord: string): Promise<RequestResult>;
}

/** Sample figures, with the Stop state replaced by what Python reports. No report means "not known". */
export function screenSnapshot(scenario: Scenario, status: SystemStatus | null): Snapshot {
  const sample = sampleSnapshot(scenario);
  return {
    ...sample,
    safety: { ...sample.safety, stopOn: status?.stopOn ?? null, stopReason: status?.stopReason ?? null },
  };
}

export function stopSource(api: DashboardApi, afterChange: () => void): ScreenDataSource {
  const then = async (request: Promise<RequestResult>) => {
    const result = await request;
    afterChange();
    return result;
  };
  return {
    requestStop: (reason) => then(api.stop(reason)),
    requestResume: (reason, confirmWord) => then(api.resume(reason, confirmWord)),
  };
}
