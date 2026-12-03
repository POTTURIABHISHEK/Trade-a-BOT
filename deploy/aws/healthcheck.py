"""
healthcheck.py

WHAT IT DOES : Docker's health check for the dashboard container: asks /api/session on port 8890 with the Host name
               the server accepts (127.0.0.1:PUBLIC_PORT). Exit 0 = healthy, 1 = not answering.
WHY NEEDED   : "docker compose ps" then shows healthy / unhealthy, and a hung server is visible.
CHANGE IT    : the HEALTHCHECK timings in deploy/aws/Dockerfile.
BUILD STAGE  : 10 (AWS)
STATUS       : BUILT 4 Dec 2026.
"""
import json
import os
import sys
import urllib.request

port = os.environ.get("PUBLIC_PORT", "8891")
request = urllib.request.Request("http://127.0.0.1:8890/api/session", headers={"Host": f"127.0.0.1:{port}"})
try:
    with urllib.request.urlopen(request, timeout=8) as reply:
        sys.exit(0 if reply.status == 200 and "loggedIn" in json.loads(reply.read()) else 1)
except (OSError, ValueError):
    sys.exit(1)
