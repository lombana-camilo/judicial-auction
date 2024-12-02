#!/bin/bash

# Wait for Scrapyd to be ready
echo "Waiting for Scrapyd to be ready..."
while ! nc -z scrapyd 6800; do
  sleep 1
done
echo "Scrapyd is up and running."

# Deploy Scrapy project to Scrapyd
echo "Deploying Scrapy project..."
scrapyd-deploy || { echo "Failed to deploy Scrapy project"; exit 1; }

# Keep the container running
tail -f /dev/null

