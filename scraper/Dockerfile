FROM python:3.9-slim

WORKDIR /app

# Install system dependencies including PostgreSQL development libraries
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    gcc \
    libffi-dev \
    zlib1g-dev \
    wget \
    firefox-esr \
    libgtk-3-0 \
    libdbus-glib-1-2 \
    libxt6 \
    libxext6 \
    libxrender1 \
    libasound2 \
    xz-utils \
    libgcc1 \
    libgconf-2-4 \
    netcat-openbsd

# Download and install GeckoDriver
ARG GECKO_VERSION=0.35.0
RUN wget -q "https://github.com/mozilla/geckodriver/releases/download/v${GECKO_VERSION}/geckodriver-v${GECKO_VERSION}-linux64.tar.gz" \
    && tar -xzf geckodriver-v${GECKO_VERSION}-linux64.tar.gz \
    && mv geckodriver /usr/local/bin/ \
    && chmod +x /usr/local/bin/geckodriver \
    && rm geckodriver-v${GECKO_VERSION}-linux64.tar.gz

# Copy project requirements
COPY requirements.txt requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the Scrapy project
COPY . .

# Copy the entry script
COPY docker_entry_point.sh /docker_entry_point.sh
RUN chmod +x /docker_entry_point.sh

# Use the custom entry script
ENTRYPOINT ["/docker_entry_point.sh"]
