#!/usr/bin/env bash
# setup_server.sh - run ONCE on a new EC2 server (Ubuntu 24.04 LTS), from the project folder:
#     bash deploy/aws/setup_server.sh
# Installs Docker + the compose and buildx plugins (Docker's official repository), sets the India time zone, makes
# data/ and runtime/ writable by the container user (uid 1000 = the "ubuntu" user), and checks the .env file.
# It opens NO port: the dashboard is reached through an SSH tunnel only.
set -euo pipefail
cd "$(dirname "$0")/../.."

. /etc/os-release
if [ "$ID" != "ubuntu" ]; then
  echo "This script is for Ubuntu 24.04. On another system install Docker Engine + compose plugin by hand."
  exit 1
fi

if ! command -v docker >/dev/null 2>&1; then
  sudo apt-get update -y
  sudo apt-get install -y ca-certificates curl tmux git
  sudo install -m 0755 -d /etc/apt/keyrings
  sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
  sudo chmod a+r /etc/apt/keyrings/docker.asc
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu ${VERSION_CODENAME} stable" \
    | sudo tee /etc/apt/sources.list.d/docker.list >/dev/null
  sudo apt-get update -y
  sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
  sudo systemctl enable --now docker
  sudo usermod -aG docker "$USER"
  echo ">>> Docker installed. Type 'exit', SSH in again, and re-run this script (so docker works without sudo)."
  exit 0
fi

sudo timedatectl set-timezone Asia/Kolkata || true

mkdir -p data runtime/dry_run              # runtime/dry_run missing = Stop switch reads "stopped" (safe default)
sudo chown -R 1000:1000 data runtime

if [ ! -f .env ]; then
  printf '# Private settings. Never share or commit.\nDASHBOARD_PASSWORD=\nGEMINI_API_KEY=\nKOTAK_CONSUMER_KEY=\n' > .env
  echo ">>> Created an empty .env: fill DASHBOARD_PASSWORD, GEMINI_API_KEY, and KOTAK_CONSUMER_KEY with:  nano .env"
fi
chmod 600 .env
sudo chown 1000:1000 .env

docker --version
docker compose version
echo ">>> Setup done. Next: docker compose build --pull --no-cache && docker compose up -d && docker compose ps"
