# judicial-auction

[![CI](https://github.com/lombana-camilo/judicial-auction/actions/workflows/ci.yml/badge.svg)](https://github.com/lombana-camilo/judicial-auction/actions/workflows/ci.yml)

Scrapy project that reads the Rama Judicial portal
(https://publicacionesprocesales.ramajudicial.gov.co) into Postgres.
It collects the portal's catalogue (departments, municipalities, courts) and its judicial
auction notices (remates).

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

## Crawling politely

The portal is a public government service, so the scraper:

- obeys `robots.txt` and sends a User-Agent with this repository's URL;
- makes at most 4 parallel requests to the portal, with a 0.5 s base delay, and AutoThrottle
  slows it further when the portal responds slowly;
- works out date windows in Bogotá time (`America/Bogota`), the portal's own time zone;
- skips web pages served instead of a document (an expired session, an error page), and
  pages of a PDF that cannot be read, logging each one, so a run never stores the wrong file.

## Documents and encryption at rest

A remate's documents (usually the *aviso* or *acta de remate* PDF) name the debtor, the
creditors and the property, so they are personal data. `fetchRemateDocumentsSpider` stores
each file and its extracted text **only encrypted**, with
[Fernet](https://cryptography.io/en/latest/fernet/) (AES-128-CBC + HMAC-SHA256): a modified
ciphertext or the wrong key fails to decrypt instead of returning garbage. Only metadata
without personal data stays readable: file name, type, size, SHA-256 of the original, text
length.

```bash
cd scraper
python -m helpers.encryption                       # prints a new key; put it in .env:
                                                   #   DOCUMENTS_ENCRYPTION_KEYS=<key>
scrapy crawl fetchRemateDocumentsSpider -a days=30
python -m db.read_document --list                  # stored documents (no decryption)
python -m db.read_document <file_uuid>             # decrypt and print the text
python -m db.read_document <file_uuid> --out a.pdf # decrypt the original; checks its SHA-256
```

- The key lives only in the environment (`.env`, git-ignored), never in the code, the image
  or the database. Without it the stored documents cannot be read, so back it up.
- **Key rotation:** set `DOCUMENTS_ENCRYPTION_KEYS=<new>,<old>` (the first key encrypts, all
  decrypt), re-encrypt with `DocumentCipher.rotate()`, then remove the old key.
- PDFs without a text layer (scans) are stored with `text_chars = 0`; they would need OCR.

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
| `fetchRematesSpider` | `remates` | Auction notices of the last 7 days (`-a days=30` for more) in the active municipalities; `-a all=1` for the whole country |
| `fetchRemateDocumentsSpider` | `remate_documents` | Revisits remates from the last 7 days (`-a days=30` for more) and downloads the documents not stored yet, **encrypted at rest** |

```bash
scrapy crawl fetchDepartmentsSpider
scrapy crawl fetchMunicipalitiesSpider
# choose what to scrape, e.g. in psql:
#   UPDATE rpa_judicial.municipalities SET active = true WHERE name ILIKE 'envigado';
scrapy crawl fetchCourtsSpider
scrapy crawl fetchRematesSpider -a days=30    # remates of the active municipalities
scrapy crawl fetchRematesSpider -a all=1      # remates of the last week, whole country
```

Each remate keeps the portal's article id (so re-runs update instead of duplicating), title,
publication date, court code and name, municipality, department and the link to its detail page.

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
| `mypy` | Type check (`scraper/` and `tests/`) |
| `pre-commit run --all-files` | Every hook on the whole repo |

Rules live in `pyproject.toml`; hooks in `.pre-commit-config.yaml`.

### Tests

```bash
pytest                                            # parser and URL tests, offline
# Database tests write rows: point them at a throwaway database
docker exec judicial_auction_db createdb -U scraper judicial_auction_test
RUN_DB_TESTS=1 POSTGRES_DB=judicial_auction_test pytest
```

## CI

`.github/workflows/ci.yml` runs on every PR into `main` and on every push to `main`:

| Job | Checks |
|---|---|
| Lint and format | Every pre-commit hook: Ruff lint and format, whitespace, YAML/TOML, private keys |
| Type check and tests | `mypy`, then `pytest` with the database tests against a Postgres service container |
| Security scans | gitleaks over the whole history, pip-audit on `requirements.txt` |
| Docker image | Builds the image, checks it starts as a non-root user, scans it with Trivy |
| Publish image | After a merge to `main`: pushes `ghcr.io/lombana-camilo/judicial-auction` (`latest` and the commit SHA) |

Actions are pinned to commit SHAs and run with read-only permissions. Dependabot opens weekly
updates for Python packages, the base image and the actions. Reviewed gitleaks findings are
listed in `.gitleaksignore` with the reason.

## Layout

```
scraper/
  config/envs.py        settings read from .env
  db/postgres.py        SQLAlchemy engine and session
  db/init_db.py         creates the schema and tables
  db/models/            departments, municipalities, courts_all, remates, remate_documents
  helpers/              database access, portal URLs, encryption, PDF text
  scraper/spiders/      the spiders
  scraper/settings.py   Scrapy settings
```

## License

The code is MIT licensed (see `LICENSE`). Scraped data belongs to its publishers.
