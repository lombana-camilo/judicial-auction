# syntax=docker/dockerfile:1

# ---- Build stage: install the dependencies into a virtualenv -------------------------------
FROM python:3.15-slim AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install -r requirements.txt

# ---- Runtime stage: only the virtualenv and the code, run as a non-root user ---------------
FROM python:3.15-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

# Apply Debian security fixes released after the base image was built, then drop the apt lists
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

RUN groupadd --system scraper && useradd --system --gid scraper --no-create-home scraper

COPY --from=builder /opt/venv /opt/venv
COPY --chown=scraper:scraper scraper /app/scraper

WORKDIR /app/scraper
USER scraper

CMD ["scrapy", "list"]
