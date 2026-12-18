FROM --platform=$BUILDPLATFORM node:22-slim AS ui
WORKDIR /ui
COPY ui/package.json ui/package-lock.json* ui/bun.lock* ./
RUN npm install
COPY ui/ ./
RUN npx vite build --outDir /ui_dist

FROM denoland/deno:bin AS deno

FROM python:3.12-slim
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg libmediainfo0v5 \
    && rm -rf /var/lib/apt/lists/*
COPY --from=deno /deno /usr/local/bin/deno
WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
COPY --from=ui /ui_dist ./src/keo/web/ui_dist
RUN pip install --no-cache-dir . \
    && useradd -m -u 1000 -s /bin/sh keo \
    && mkdir -p /music /data /config /secrets \
    && chown -R 1000:1000 /app /music /data /config /secrets
USER 1000:1000
ENV KEO_MUSIC_DIR=/music \
    KEO_DATA_DIR=/data \
    KEO_CONFIG=/config/keo.toml \
    PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["uvicorn", "--factory", "keo.main:build_app", "--host", "0.0.0.0", "--port", "8000"]
