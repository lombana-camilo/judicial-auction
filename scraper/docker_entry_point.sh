#!/bin/bash

cd /app/scraper
# Start Scrapyd
echo "Starting Scrapyd..."
scrapyd &

# Wait for Scrapyd to be ready
echo "Waiting for Scrapyd to be ready..."
while ! nc -z localhost 6800; do
  sleep 2
done
echo "Scrapyd is up and running."

# Deploy Scrapy project to Scrapyd
echo "Deploying Scrapy project..."
scrapyd-deploy || { echo "Failed to deploy Scrapy project"; exit 1; }

# Keep the container running
echo "Scrapyd is running, deployment complete. Container is ready."
tail -f /dev/null

