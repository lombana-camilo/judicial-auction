# judicial-auction

Scrapy project that reads the Rama Judicial portal
(https://publicacionesprocesales.ramajudicial.gov.co) into Postgres.
The base collects the portal's catalogue: departments, municipalities and courts.
Judicial auctions (remates) are built on top of it next.

## Requirements

- Python 3.12
- Docker (for the local Postgres)

## Run locally

```bash
cp .env.example .env                 # local database settings
docker compose up -d                 # Postgres on localhost:5434

python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cd scraper
python -m db.init_db                 # creates schema rpa_judicial and its tables
scrapy list                          # the available spiders
```

## Run with Docker

The scraper also runs as a container next to the database; no local Python needed.

```bash
docker compose --profile scraper build                          # build the image
docker compose run --rm scraper python -m db.init_db           # create the tables
docker compose run --rm scraper scrapy crawl fetchDepartmentsSpider
```

The image (`Dockerfile`) is multi-stage: dependencies are installed in a build stage and only the
virtualenv and `scraper/` are copied into a slim runtime image, which runs as a non-root user.
`.dockerignore` keeps `.env`, `.git` and local files out of the build.

> Apple M4 with Docker Engine 27.4: `cryptography` 47+ crashes with "Illegal instruction" inside
> Linux containers (a Docker VM issue, not a project one). Fixed by updating Docker Desktop
> (verified on Engine 29.9.3).

## Spiders

Run from `scraper/`, in this order:

| Spider | Fills | Notes |
|---|---|---|
| `fetchDepartmentsSpider` | `departments` | One request |
| `fetchMunicipalitiesSpider` | `municipalities` | One request per department |
| `fetchCourtsSpider` | `courts_all` | Only municipalities with `active = true`; `-a all=1` for every municipality |

```bash
scrapy crawl fetchDepartmentsSpider
scrapy crawl fetchMunicipalitiesSpider
# choose what to scrape, e.g. in psql:
#   UPDATE rpa_judicial.municipalities SET active = true WHERE name ILIKE 'envigado';
scrapy crawl fetchCourtsSpider
```

Inspect the data:

```bash
docker exec -it judicial_auction_db psql -U scraper -d judicial_auction
```

## Development

```bash
pip install -r requirements-dev.txt
pre-commit install                   # runs the checks below on every commit
```

| Command | What it does |
|---|---|
| `ruff check .` | Lint: errors, unused code, import order, naming, likely bugs, security |
| `ruff check . --fix` | Lint and apply the safe fixes |
| `ruff format .` | Format the code |
| `pre-commit run --all-files` | Every hook on the whole repo |

Rules live in `pyproject.toml`; hooks in `.pre-commit-config.yaml`.

## Layout

```
scraper/
  config/envs.py        settings read from .env
  db/postgres.py        SQLAlchemy engine and session
  db/init_db.py         creates the schema and tables
  db/models/            departments, municipalities, courts_all
  helpers/              database access and portal URL builder
  scraper/spiders/      the spiders
  scraper/settings.py   Scrapy settings
```
