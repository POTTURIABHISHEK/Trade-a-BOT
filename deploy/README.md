# deploy: running the tool on AWS

Added 4 Dec 2026. The tool runs on one EC2 server in Mumbai (`ap-south-1`) as Docker containers, built fresh from the
code. **Paper only: nothing here sends an order.**

| File | What it is |
|---|---|
| `../compose.yaml` | The services: `dashboard` (always on), `paper-day` (on request), `check` (on request) |
| `aws/Dockerfile` | The image: screens built with Node, served by Python 3.12; targets `app` and `check` |
| `aws/Dockerfile.dockerignore` | Keeps `.env`, keys, `data/`, `runtime/` and `research/` out of the image |
| `aws/serve.py` | The dashboard + hourly IPO refresh + weekday-evening long-term paper trader (as `Open Dashboard.bat`) |
| `aws/healthcheck.py` | Docker health check (`docker compose ps` shows healthy / unhealthy) |
| `aws/setup_server.sh` | One-time server setup on Ubuntu 24.04: Docker, India time zone, folder owners, `.env` |

## Safety: why port 8891 is never opened

The dashboard has a password over plain HTTP only; HTTPS and the authenticator login are not built. So:
- it is published on the server's **127.0.0.1:8891 only**, and reached through an **SSH tunnel** (encrypted by SSH);
- the security group opens **port 22 from your own IP only**, nothing else;
- the server also refuses any request whose address is not `127.0.0.1:8891` / `localhost:8891` (HTTP 403).

Putting it on the open internet needs HTTPS and the authenticator login first (a separate, planned project).

## What is copied to the server, and what is not

- The **code** comes from git. `research/` is never pushed, so it is never on the server (the tool runs without it).
- The **data** (`data/`) is not in git or the image. Copy what the server needs (steps below). The command leaves out
  the large Kotak history and research folders. Kotak's data is for personal use only: keep the server private.
- `.env` (dashboard password, Gemini key) is typed on the server and mounted read-only. It is never in the image.

## 1. Create the server (AWS console)

1. EC2 → region **Asia Pacific (Mumbai) ap-south-1** → Launch instance.
2. Image **Ubuntu Server 24.04 LTS (x86_64)**; type **t3.medium** (4 GB: the paper trader's price table needs memory);
   storage **30 GB gp3**.
3. Key pair: create one, e.g. `abhi-trader.pem`, and save it on the PC (e.g. `C:\Users\User\.ssh\abhi-trader.pem`).
4. Security group: **SSH (22) from My IP only.** No other inbound rule.
5. Optional: an Elastic IP, so the address stays the same after a restart.

## 2. From the PC: connect (PowerShell)

```powershell
icacls "C:\Users\User\.ssh\abhi-trader.pem" /inheritance:r /grant:r "$($env:USERNAME):R"
ssh -i "C:\Users\User\.ssh\abhi-trader.pem" ubuntu@<SERVER-IP>
```

## 3. On the server: code, setup, password

```bash
git clone https://github.com/POTTURIABHISHEK/Trade-a-BOT.git
cd Trade-a-BOT
bash deploy/aws/setup_server.sh        # first time it installs Docker, then asks you to log in again
exit
```
SSH in again, then:
```bash
cd Trade-a-BOT
bash deploy/aws/setup_server.sh        # second run: time zone, folders, .env
nano .env                              # DASHBOARD_PASSWORD=..., GEMINI_API_KEY=..., KOTAK_CONSUMER_KEY=...   (Ctrl+O, Enter, Ctrl+X)
```

## 4. From the PC: copy the data (PowerShell, in the project folder)

```powershell
cd C:\Users\User\Desktop\Abhi-AI-Trader
tar -czf $env:TEMP\abhi-data.tgz --exclude=data/kotak_history --exclude=data/kotak_sample --exclude=data/intraday_prices_with_gaps --exclude=data/needs_checking_before_use data
scp -i "C:\Users\User\.ssh\abhi-trader.pem" $env:TEMP\abhi-data.tgz ubuntu@<SERVER-IP>:~/
```
On the server:
```bash
cd ~/Trade-a-BOT
tar -xzf ~/abhi-data.tgz && rm ~/abhi-data.tgz
sudo chown -R 1000:1000 data runtime
```

## 5. On the server: build fresh, start, check

```bash
docker compose build --pull --no-cache     # fresh images: nothing reused from an old build
docker compose up -d                       # starts the dashboard (restarts by itself after a reboot)
docker compose ps                          # wait for STATUS "Up ... (healthy)" (about 1 minute)
docker compose logs -f dashboard           # Ctrl+C to leave the log (the server keeps running)
```
Full check (every Python test, the preflight, a dashboard check; about 5 minutes):
```bash
docker compose --profile check build --no-cache check
docker compose --profile check run --rm check
```

## 6. From the PC: open the dashboard through the tunnel

```powershell
ssh -i "C:\Users\User\.ssh\abhi-trader.pem" -N -L 8891:127.0.0.1:8891 ubuntu@<SERVER-IP>
```
Keep that window open and browse to **http://127.0.0.1:8891/** (log in with the `.env` password).
If 8891 is busy on the PC (`Docker Dashboard.bat` uses it), stop that container first.

## 7. Live Paper Day (automatic on weekday mornings)

When `KOTAK_CONSUMER_KEY` is set in `.env` (and `AUTO_LIVE_PAPER=1` in `compose.yaml`), the `dashboard` container
automatically runs `paper_preflight.py` and `live_paper_day.py --auto` on weekday mornings (09:15–15:10 IST), once per
day, finishing around 15:47 IST. No `tmux` or manual key entry is required.

To run it manually instead (e.g. if `KOTAK_CONSUMER_KEY` is not in `.env`, or to answer missing-day prompts interactively):
```bash
cd ~/Trade-a-BOT
tmux new -s paper                          # later: tmux attach -t paper
docker compose run --rm paper-day          # preflight, then: type yes, paste the Kotak key
# leave it running: Ctrl+B then D (detach). It finishes by itself at about 15:47.
```

## 8. Open it from other laptops and phones: Tailscale (free, no domain, no public port)

Tailscale makes a private network of your own devices. The server joins it, and `tailscale serve` forwards
`https://abhi-trader.<tailnet>.ts.net` to the dashboard on `127.0.0.1:8891`. Only devices signed in to YOUR Tailscale
account can reach it. Nothing is opened in the AWS security group (keep: SSH 22 from your IP only; never 8891, 80, 443).
The SSH tunnel in section 6 keeps working.

1. Once, in a browser: create a free account at https://login.tailscale.com (Google / Microsoft / GitHub sign-in),
   then open https://login.tailscale.com/admin/dns and switch on **HTTPS Certificates**.
2. On the server (after `git pull`):
   ```bash
   cd ~/Trade-a-BOT
   git pull
   bash deploy/aws/setup_tailscale.sh      # prints a sign-in link: open it on your PC, sign in; the script does the rest
   ```
   It ends with the address, like `https://abhi-trader.tail1234.ts.net/`, and recreates the dashboard.
3. In https://login.tailscale.com/admin/machines: server's `...` menu -> **Disable key expiry** (else it drops off
   after 180 days).
4. On each laptop / phone: install Tailscale (https://tailscale.com/download), sign in with the SAME account, then
   open the address from step 2 and log in with the `.env` password.

Check on the server: `sudo tailscale status`, `sudo tailscale serve status`, `docker compose logs --tail 5 dashboard`
(it prints `Extra allowed host names (Tailscale): ...`).
Remove a device: https://login.tailscale.com/admin/machines -> its menu -> Delete. Turn it all off:
`sudo tailscale serve reset`, delete the `ALLOWED_HOSTS` line in `.env`, `docker compose up -d --force-recreate dashboard`.
Safety: the dashboard still answers only to `127.0.0.1:8891`, `localhost:8891` and the names in `ALLOWED_HOSTS`;
any other name gets "Refused" (403). Login is still a password only (no authenticator yet): do not share the
tailnet with other people, and do not turn on Tailscale Funnel (it would publish the dashboard to the internet).

## Everyday commands (on the server, in ~/Trade-a-BOT)

| Task | Command |
|---|---|
| State and health | `docker compose ps` |
| Logs | `docker compose logs --tail 100 dashboard` |
| Stop new entries | `docker compose run --rm dashboard python -I tools/stop_switch.py stop "reason"` |
| Resume | `docker compose run --rm -it dashboard python -I tools/stop_switch.py resume "reason"` |
| Restart | `docker compose restart dashboard` |
| Stop everything | `docker compose down` |
| Update to new code | `git pull && docker compose build --pull --no-cache && docker compose up -d && docker compose ps` |
| Back up the data | `tar -czf ~/abhi-data-$(date +%F).tgz data runtime` then `scp` it to the PC |
| Free old images | `docker image prune -f` |

## Roll back

```bash
git log --oneline -5
git checkout <older-commit>
docker compose build --no-cache && docker compose up -d
git checkout main                          # when the fix is in
```
