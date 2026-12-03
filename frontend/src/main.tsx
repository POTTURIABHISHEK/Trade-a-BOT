/*
main.tsx

WHAT IT DOES : Starts the screens in the browser.
WHY NEEDED   : It is the single starting point.
CHANGE IT    : rarely; only when the way the screens start changes.
BUILD STAGE  : 8 (Controller, dashboard, reports)
STATUS       : BUILT (stage 8, screens only).
*/
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./App";
import { dashboardApi } from "./services/dashboardApi";
import "@fontsource-variable/inter/wght.css";
import "./styles/theme.css";
import "./styles/layout.css";
import "./styles/components.css";
import "./styles/motion.css";
import "./styles/looks.css";

const root = document.getElementById("root");
if (!root) throw new Error("the page has no place for the screens");
createRoot(root).render(
  <StrictMode>
    <App api={dashboardApi} />
  </StrictMode>,
);
