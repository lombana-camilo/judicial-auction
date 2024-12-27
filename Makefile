# Paths and Environment Variables
PROJECT_NAME = rpa_judicial_scraping
REGISTRY_URL = registry.gitlab.com/domuslab/rocket/rpa
SCRAPER_IMAGE_NAME = $(REGISTRY_URL)/$(PROJECT_NAME)/scraper
SCRAPYD_IMAGE_NAME = $(REGISTRY_URL)/$(PROJECT_NAME)/scrapyd
FILEBROWSER_IMAGE_NAME = $(REGISTRY_URL)/$(PROJECT_NAME)/filebrowser
TAG_PROD = latest
TAG_DEV = dev

# Config
.ONESHELL:
.DEFAULT_GOAL := help

# Help
help:
	@echo "Available commands:"
	@echo "  docker_build_scraper      Build the Scraper Docker image"
	@echo "  docker_build_scrapyd      Build the Scrapyd Docker image"
	@echo "  docker_build_filebrowser  Build the FileBrowser Docker image"
	@echo "  docker_build_all          Build all Docker images"
	@echo "  docker_push_scraper       Push the Scraper Docker image"
	@echo "  docker_push_scrapyd       Push the Scrapyd Docker image"
	@echo "  docker_push_filebrowser   Push the FileBrowser Docker image"
	@echo "  docker_push_all           Push all Docker images"
	@echo "  deploy_prod               Build and push all images for production"
	@echo "  deploy_dev                Build and push all images for development"
	@echo "  clean                     Clean up Docker images"

# Build Commands
docker_build_scraper:
	@echo "Building Scraper Docker image with tag: $(TAG_PROD)..."
	docker build -t $(SCRAPER_IMAGE_NAME):$(TAG_PROD) -f Dockerfile.scrapy .

docker_build_scrapyd:
	@echo "Building Scrapyd Docker image with tag: $(TAG_PROD)..."
	docker build -t $(SCRAPYD_IMAGE_NAME):$(TAG_PROD) -f Dockerfile.scrapyd .

docker_build_filebrowser:
	@echo "Building FileBrowser Docker image with tag: $(TAG_PROD)..."
	docker build -t $(FILEBROWSER_IMAGE_NAME):$(TAG_PROD) -f Dockerfile.filebrowser .

docker_build_all: docker_build_scraper docker_build_scrapyd docker_build_filebrowser
	@echo "Built all Docker images."

docker_build_scraper_dev:
	@echo "Building Scraper Docker image with tag: $(TAG_DEV)..."
	docker build -t $(SCRAPER_IMAGE_NAME):$(TAG_DEV) -f Dockerfile.scrapy .

docker_build_scrapyd_dev:
	@echo "Building Scrapyd Docker image with tag: $(TAG_DEV)..."
	docker build -t $(SCRAPYD_IMAGE_NAME):$(TAG_DEV) -f Dockerfile.scrapyd .

docker_build_filebrowser_dev:
	@echo "Building FileBrowser Docker image with tag: $(TAG_DEV)..."
	docker build -t $(FILEBROWSER_IMAGE_NAME):$(TAG_DEV) -f Dockerfile.filebrowser .

docker_build_all_dev: docker_build_scraper_dev docker_build_scrapyd_dev docker_build_filebrowser_dev
	@echo "Built all Docker images for development."

# Push Commands
docker_push_scraper:
	@echo "Pushing Scraper Docker image with tag: $(TAG_PROD)..."
	docker push $(SCRAPER_IMAGE_NAME):$(TAG_PROD)

docker_push_scrapyd:
	@echo "Pushing Scrapyd Docker image with tag: $(TAG_PROD)..."
	docker push $(SCRAPYD_IMAGE_NAME):$(TAG_PROD)

docker_push_filebrowser:
	@echo "Pushing FileBrowser Docker image with tag: $(TAG_PROD)..."
	docker push $(FILEBROWSER_IMAGE_NAME):$(TAG_PROD)

docker_push_all: docker_push_scraper docker_push_scrapyd docker_push_filebrowser
	@echo "Pushed all Docker images."

docker_push_scraper_dev:
	@echo "Pushing Scraper Docker image with tag: $(TAG_DEV)..."
	docker push $(SCRAPER_IMAGE_NAME):$(TAG_DEV)

docker_push_scrapyd_dev:
	@echo "Pushing Scrapyd Docker image with tag: $(TAG_DEV)..."
	docker push $(SCRAPYD_IMAGE_NAME):$(TAG_DEV)

docker_push_filebrowser_dev:
	@echo "Pushing FileBrowser Docker image with tag: $(TAG_DEV)..."
	docker push $(FILEBROWSER_IMAGE_NAME):$(TAG_DEV)

docker_push_all_dev: docker_push_scraper_dev docker_push_scrapyd_dev docker_push_filebrowser_dev
	@echo "Pushed all Docker images for development."

# Deploy Commands
deploy_prod: docker_build_all docker_push_all
	@echo "Production deployment complete for all services."

deploy_dev: docker_build_all_dev docker_push_all_dev
	@echo "Development deployment complete for all services."

# Clean
clean:
	@echo "Cleaning up Docker images..."
	docker rmi $(SCRAPER_IMAGE_NAME):$(TAG_PROD) || true
	docker rmi $(SCRAPYD_IMAGE_NAME):$(TAG_PROD) || true
	docker rmi $(FILEBROWSER_IMAGE_NAME):$(TAG_PROD) || true
	docker rmi $(SCRAPER_IMAGE_NAME):$(TAG_DEV) || true
	docker rmi $(SCRAPYD_IMAGE_NAME):$(TAG_DEV) || true
	docker rmi $(FILEBROWSER_IMAGE_NAME):$(TAG_DEV) || true
	@echo "Cleaned up Docker images."
