from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional


@dataclass(frozen=True)
class Config:
    base_url: str
    page_path_template: str
    pages: str
    output_csv: str
    raw_jsonl: str
    processed_csv: str
    user_agent: str
    sleep_seconds: float
    timeout_seconds: float


def _strip_quotes(s: str) -> str:
    s = s.strip()
    if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
        return s[1:-1]
    return s


def load_config(path: Path) -> Config:
    # Minimal YAML-like parser: key: "value"
    raw = path.read_text(encoding="utf-8").splitlines()
    d: Dict[str, str] = {}
    for ln in raw:
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        if ":" not in ln:
            continue
        k, v = ln.split(":", 1)
        d[k.strip()] = _strip_quotes(v.strip())

    return Config(
        base_url=d.get("base_url", "https://books.toscrape.com/"),
        page_path_template=d.get("page_path_template", "catalogue/page-{page}.html"),
        pages=d.get("pages", "1-1"),
        output_csv=d.get("output_csv", "data/output/books.csv"),
        raw_jsonl=d.get("raw_jsonl", "data/raw/books_raw.jsonl"),
        processed_csv=d.get("processed_csv", "data/processed/books_processed.csv"),
        user_agent=d.get("user_agent", "web-scraper-etl/0.1"),
        sleep_seconds=float(d.get("sleep_seconds", "0.0")),
        timeout_seconds=float(d.get("timeout_seconds", "20")),
    )


def resolve_pages(config_pages: str, override: Optional[str]) -> list[int]:
    s = (override or config_pages).strip()
    if "-" in s:
        a, b = s.split("-", 1)
        start = int(a.strip())
        end = int(b.strip())
        if end < start:
            start, end = end, start
        return list(range(start, end + 1))

    parts = [p.strip() for p in s.split(",") if p.strip()]
    return sorted({int(p) for p in parts})
