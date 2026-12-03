#!/usr/bin/env bash
# setup_tailscale.sh - run ONCE on the server, from the project folder:   bash deploy/aws/setup_tailscale.sh
# Puts the dashboard on your PRIVATE Tailscale network (free personal plan), so your own laptops and phone can open it
# from anywhere, with no public port and no domain:
#   1. installs Tailscale (official installer, https://tailscale.com/install.sh) and signs this server in;
#   2. "tailscale serve" forwards  https://<name>.<tailnet>.ts.net  ->  127.0.0.1:8891  (tailnet devices only);
#   3. writes ALLOWED_HOSTS=<that name> to .env and recreates the dashboard container so it answers to that name.
# Nothing is opened in the AWS security group. Keep it: SSH (22) from your IP only, and NO 8891, 80 or 443.
set -euo pipefail
cd "$(dirname "$0")/../.."

if ! command -v tailscale >/dev/null 2>&1; then
  curl -fsSL https://tailscale.com/install.sh | sh
fi

if ! sudo tailscale status >/dev/null 2>&1; then
  echo ">>> Open the link below in a browser on your PC and sign in (Google, Microsoft or GitHub account)."
  echo ">>> Use the SAME account on every laptop and phone you want to connect."
  sudo tailscale up --hostname=abhi-trader
fi

NAME="$(sudo tailscale status --json | python3 -c 'import json,sys; print(json.load(sys.stdin)["Self"]["DNSName"].rstrip("."))')"
if [ -z "$NAME" ]; then
  echo "Could not read this server's Tailscale name. Run: sudo tailscale status"
  exit 1
fi
echo ">>> This server's private name: $NAME"

# HTTPS for the tailnet name needs "HTTPS Certificates" switched on once at https://login.tailscale.com/admin/dns
if ! sudo tailscale serve --bg http://127.0.0.1:8891; then
  echo ">>> tailscale serve failed. Switch on HTTPS Certificates at https://login.tailscale.com/admin/dns, then run this script again."
  exit 1
fi

[ -f .env ] || { echo ".env is missing: run bash deploy/aws/setup_server.sh first."; exit 1; }
# rewrite the one line in place (same file, so nothing else in .env changes)
{ grep -v '^ALLOWED_HOSTS=' .env || true; echo "ALLOWED_HOSTS=$NAME"; } > .env.new
cat .env.new > .env && rm .env.new
chmod 600 .env

docker compose up -d --force-recreate dashboard
sleep 8
docker compose ps
docker compose logs --tail 5 dashboard
echo
echo ">>> Done. On any device signed in to your Tailscale account open:   https://$NAME/"
echo ">>> Then log in with the DASHBOARD_PASSWORD from .env."
echo ">>> In https://login.tailscale.com/admin/machines: open this server's menu and choose 'Disable key expiry',"
echo ">>> otherwise it drops off your network after 180 days."
