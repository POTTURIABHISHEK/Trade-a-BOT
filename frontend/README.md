# frontend

The screens, written in React with TypeScript. **Suggestions, trades, limits and history are made-up sample data. The login, the Stop switch and the System screen are real, for this PC.** Do not put them online.

**To open them:** double-click `Open Dashboard.bat` in the project folder, then log in. Only this PC can reach them, at http://127.0.0.1:8890. Close the black window to stop them.

**Password:** the `DASHBOARD_PASSWORD` line in the `.env` file in the project folder. Edit it to change the password. Git is told to ignore that file. Never share it.

| Screen | What it shows |
|---|---|
| Today, Open trades, History | Sample data |
| Safety | The real Stop switch; sample limit figures |
| System | Real download progress, strategy test state and Stop state |
| 3D agents | A picture of the design and how much of each part is built. No live activity |

| Folder or file | What it is for |
|---|---|
| `src/` | The screens |
| `public/` | The browser tab picture |
| `package.json` | The packages used, with exact versions (`package-lock.json` records all of them). `three` draws the 3D parts and `@fontsource-variable/inter` is the font, served from this PC |
| `vite.config.ts` | How the screens are built |

The screens use one dark theme. They work on a PC and at phone width.

Commands, in this folder: `npm run check` (type check), `npm test`, `npm run build`. The dashboard shows the last build; `Open Dashboard.bat` builds before it starts. `npm run dev` alone cannot log in, because it does not start Python.

## Rules
- Trading rules, limits and money calculations stay in Python. The screens only show results and send requests.
- No keys or passwords in anything here: everything in the browser can be read. Python checks the password.
- A screen never says something happened unless Python confirms it.
- Movement never hides or delays a warning, and can be switched off.

## Not built
Authenticator login, HTTPS, real suggestions and trades, a warning for old live prices, and Close All. All of the login and HTTPS work is needed before going online.
