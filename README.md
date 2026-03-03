# Web Scraper ETL (Deterministic / Config-Driven)

Config-driven ETL pipeline that extracts paginated HTML listings from books.toscrape.com, captures raw JSONL, normalizes fields, and emits deterministic CSV output.

## Run

python -m scraper_etl.run configs/scraper.yaml

## Skills Demonstrated

- Python packaging (src layout)
- Config-controlled extraction
- BeautifulSoup HTML parsing
- Deterministic normalization
- Reproducible CLI execution
