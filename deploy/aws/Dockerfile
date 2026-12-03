# AWS IMAGE (new, 4 Dec 2026): one image for the server, built fresh from the code. It holds no key, no password and
# no data: .env, data/ and runtime/ are mounted by compose.yaml at run time. Research (research/) is never in it.
#
# Targets:
#   app    - the dashboard server with the hourly IPO refresh and the evening long-term PAPER trader
#            (deploy/aws/serve.py); also runs the Live Paper Day and the helper tools. PAPER ONLY: no order code runs.
#   check  - app + the screen tests: runs docker/container_check.py (every Python test, preflight, dashboard check).
#
# Build: docker compose build            (compose.yaml at the project root; plain "docker build" works too:
#        docker build -f deploy/aws/Dockerfile --target app -t abhi-ai-trader:latest .)

# ---------------------------------------------------------------- screens: built once, served by Python
FROM node:24.21.0-slim AS screens
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

# ---------------------------------------------------------------- screens checked (only built for the check target)
FROM screens AS screens-checked
# one test file at a time: a small VM times out starting parallel workers (2 Dec 2026)
RUN npx vitest run --no-file-parallelism && touch /app/frontend/dist/.screens-tested

# ---------------------------------------------------------------- the server image
FROM python:3.12.6-slim AS app
ARG APP_UID=1000
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 TZ=Asia/Kolkata PUBLIC_PORT=8891
WORKDIR /app
# Same pins as pyproject.toml (paper + research extras + test): pytest is needed by the paper preflight's own check.
RUN pip install --no-cache-dir pydantic==2.14.1 tzdata==2026.5 pandas==2.3.3 numpy==2.5.3 pypdf==6.21.2 \
        reportlab==5.1.0 pytest==9.1.1 \
 && useradd --uid "${APP_UID}" --create-home --shell /usr/sbin/nologin trader
COPY --chown=trader:trader . .
COPY --from=screens --chown=trader:trader /app/frontend/dist /app/frontend/dist
RUN mkdir -p data runtime && chown trader:trader data runtime
USER trader
EXPOSE 8890
HEALTHCHECK --interval=60s --timeout=10s --start-period=60s --retries=3 \
    CMD ["python", "-I", "deploy/aws/healthcheck.py"]
CMD ["python", "-I", "deploy/aws/serve.py"]

# ---------------------------------------------------------------- the check image
FROM app AS check
COPY --from=screens-checked --chown=trader:trader /app/frontend/dist /app/frontend/dist
CMD ["python", "-I", "docker/container_check.py"]
