# dashboard

The Python side of your private screen. The screens themselves are in `frontend/`.

| File | What it does |
|---|---|
| `web_app.py` | Serves the screens and answers their requests, including the saved long-term facts (after login, read only). This PC only |
| `login.py` | Checks the password (from `.env`) and remembers the login for up to 8 hours, until the tool is closed |
| `controls.py` | Stop and resume, download progress, strategy test state. Close All is not built |

Start it with `Open Dashboard.bat`, or `python -I tools/open_dashboard.py`.

**Before going online:** authenticator code, HTTPS, a strong new password, and a security review. This small server is meant for one PC only.
