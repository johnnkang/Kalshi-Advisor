# ---- Stage 1: build the frontend (Vite) ----
FROM node:20-alpine AS frontend
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# ---- Stage 2: Python runtime that serves the API + the built SPA ----
FROM python:3.12-slim
WORKDIR /app

# Install backend deps first for better layer caching.
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Backend source.
COPY backend/ ./

# Built SPA from stage 1, served by FastAPI at "/".
COPY --from=frontend /app/frontend/dist ./static

ENV STATIC_DIR=/app/static \
    DB_PATH=/app/data/kalshi_advisor.db \
    PORT=8000 \
    PYTHONUNBUFFERED=1

EXPOSE 8000

# Shell form so ${PORT} (provided by Render) is expanded at runtime.
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT}
