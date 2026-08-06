# syntax=docker/dockerfile:1

FROM python:3.12-slim

# Litestream binary for continuous SQLite replication (US5).
COPY --from=litestream/litestream:0.3.13 /usr/local/bin/litestream /usr/local/bin/litestream

WORKDIR /app
RUN pip install --no-cache-dir uv

# Install dependencies against the pinned lockfile.
COPY pyproject.toml uv.lock ./
COPY src ./src
RUN uv sync --frozen --no-dev

COPY litestream.yml litestream-entrypoint.sh ./
RUN chmod +x litestream-entrypoint.sh

ENV PATH="/app/.venv/bin:${PATH}" \
    HOME_DB_PATH="/data/home.db" \
    HOME_ATTACHMENTS_DIR="/data/attachments" \
    HOME_DEBUG="0" \
    HOME_SECURE_COOKIES="1"

EXPOSE 8080
ENTRYPOINT ["./litestream-entrypoint.sh"]
