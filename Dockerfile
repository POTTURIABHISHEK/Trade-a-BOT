# CHECK IMAGE (not a live trading image): builds and tests the screens, then runs every Python test, the paper
# preflight and a dashboard server check in a clean Linux box, before code is pushed to git.
# Run: "Docker Check.bat". The key, .env and data/ are never copied in (.dockerignore); data/ can be mounted
# read-only for the run so the preflight sees the real files (Kotak data: personal use only, stays on this PC).

FROM node:24.21.0-slim AS screens
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
# one test file at a time: the Docker VM is small and parallel workers time out starting (2 Dec 2026)
RUN npx vitest run --no-file-parallelism && npm run build

FROM python:3.12.6-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 TZ=Asia/Kolkata
WORKDIR /app
RUN pip install --no-cache-dir pydantic==2.14.1 tzdata==2026.5 pytest==9.1.1 \
    pandas==2.3.3 numpy==2.5.3 pypdf==6.21.2 reportlab==5.1.0
COPY . .
COPY --from=screens /app/frontend/dist /app/frontend/dist
RUN useradd --create-home checker && chown -R checker /app
USER checker
CMD ["python", "-I", "docker/container_check.py"]
