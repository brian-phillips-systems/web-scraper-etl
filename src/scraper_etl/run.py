from __future__ import annotations

import sys
from pathlib import Path

from scraper_etl.config import load_config, resolve_pages
from scraper_etl.scrape import iter_raw_rows, raw_row_to_dict
from scraper_etl.transform import transform_rows
from scraper_etl.io import write_jsonl, write_csv


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: PYTHONPATH=src python3 -m scraper_etl.run <config_path>")
        return 2

    config_path = Path(argv[1]).expanduser().resolve()
    if not config_path.exists():
        print(f"Config file not found: {config_path}")
        return 2

    cfg = load_config(config_path)
    pages = resolve_pages(cfg.pages, None)

    # --- Extract (raw) ---
    raw_rows: list[dict] = []
    for row in iter_raw_rows(
        base_url=cfg.base_url,
        page_path_template=cfg.page_path_template,
        pages=pages,
        user_agent=cfg.user_agent,
        timeout_seconds=cfg.timeout_seconds,
        sleep_seconds=cfg.sleep_seconds,
    ):
        raw_rows.append(raw_row_to_dict(row))

    # --- Write raw capture layer ---
    raw_path = Path(cfg.raw_jsonl)
    write_jsonl(raw_path, raw_rows)

    # --- Transform (clean/normalize/dedupe/sort) ---
    clean_rows = transform_rows(raw_rows)

    # --- Write processed + final outputs ---
    fieldnames = ["page", "title", "price", "rating", "in_stock", "product_url"]

    processed_path = Path(cfg.processed_csv)
    write_csv(processed_path, clean_rows, fieldnames=fieldnames)

    final_path = Path(cfg.output_csv)
    write_csv(final_path, clean_rows, fieldnames=fieldnames)

    print("Web Scraper ETL")
    print("--------------")
    print("Config:", config_path)
    print("Pages:", pages)
    print("Raw JSONL:", raw_path, "rows=", len(raw_rows))
    print("Processed CSV:", processed_path, "rows=", len(clean_rows))
    print("Final CSV:", final_path, "rows=", len(clean_rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
