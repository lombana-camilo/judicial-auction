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
    libgcc1 \
    netcat-openbsd \
    iputils-ping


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
