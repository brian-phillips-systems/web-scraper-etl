from __future__ import annotations

import re
from typing import Iterable


def _parse_price(price_text: str) -> float:
    # Remove currency artifacts like Â£ and keep digits + dot
    cleaned = re.sub(r"[^\d.]", "", price_text)
    return float(cleaned) if cleaned else 0.0


def _parse_availability(text: str) -> bool:
    return "in stock" in text.lower()


def transform_rows(raw_rows: Iterable[dict]) -> list[dict]:
    seen = set()
    out = []

    for r in raw_rows:
        key = r.get("product_url")
        if not key or key in seen:
            continue
        seen.add(key)

        price_value = _parse_price(r.get("price_text", ""))
        rating_value = int(r.get("rating_text", 0) or 0)
        in_stock = _parse_availability(r.get("availability_text", ""))

        out.append(
            {
                "page": int(r.get("page", 0)),
                "title": r.get("title", "").strip(),
                "price": price_value,
                "rating": rating_value,
                "in_stock": in_stock,
                "product_url": key,
            }
        )

    # Deterministic ordering
    out.sort(key=lambda x: (x["page"], x["title"].lower()))
    return out
